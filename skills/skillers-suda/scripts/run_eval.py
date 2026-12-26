#!/usr/bin/env python3
"""Run trigger evaluation for a skill description.

Tests whether a skill's description causes Claude to trigger (read the skill)
for a set of queries. Outputs results as JSON.
"""

import argparse
import codecs
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from scripts.utils import parse_skill_md


def _stream_reader(stream, out_queue: "queue.Queue") -> None:
    """Read a binary stream in a background thread and push decoded lines.

    Using a thread + incremental UTF-8 decoder avoids two Windows-specific
    pitfalls that broke the prior `select.select` loop:
      - `select` on pipe FDs raises WinError 10038 on Windows (sockets only).
      - Splitting a UTF-8 multi-byte sequence across chunk boundaries
        (e.g. Korean text at an 8192-byte edge) corrupts `.decode()`.
    Lines are delimited by "\n" as emitted by `claude -p --output-format stream-json`.
    On EOF the decoder is flushed and any trailing buffer (no terminating newline)
    is still delivered, preserving the final event.
    """
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    buffer = ""
    try:
        while True:
            chunk = stream.read(8192)
            if not chunk:
                tail = decoder.decode(b"", final=True)
                if tail:
                    buffer += tail
                if buffer:
                    out_queue.put(buffer)
                break
            buffer += decoder.decode(chunk)
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                out_queue.put(line)
    except Exception as exc:
        out_queue.put(exc)
    finally:
        out_queue.put(None)


def find_project_root() -> Path:
    """Find the project root by walking up from cwd looking for .claude/.

    Mimics how Claude Code discovers its project root, so the command file
    we create ends up where claude -p will look for it.
    """
    current = Path.cwd()
    for parent in [current, *current.parents]:
        if (parent / ".claude").is_dir():
            return parent
    return current


def run_single_query(
    query: str,
    skill_name: str,
    skill_description: str,
    timeout: int,
    project_root: str,
    model: str | None = None,
    verbose: bool = False,
) -> bool | None:
    """Run a single query and return whether the skill was triggered.

    Returns None when the run itself did not happen (no CLI, login or limit
    error, crash, timeout). That is not "the skill stayed quiet": counting it
    as False would pass every should-not-trigger query.

    Creates a command file in .claude/commands/ so it appears in Claude's
    available_skills list, then runs `claude -p` with the raw query.
    Uses --include-partial-messages to detect triggering early from
    stream events (content_block_start) rather than waiting for the
    full assistant message, which only arrives after tool execution.
    """
    unique_id = uuid.uuid4().hex[:8]
    clean_name = f"{skill_name}-skill-{unique_id}"
    project_commands_dir = Path(project_root) / ".claude" / "commands"
    command_file = project_commands_dir / f"{clean_name}.md"

    # Resolve the claude executable up-front. PowerShell aliases/functions are
    # not visible to subprocess.Popen, and on Windows the real target is
    # claude.cmd / claude.exe. shutil.which handles PATHEXT and returns a full
    # path that Popen can invoke directly.
    claude_bin = shutil.which("claude")
    if not claude_bin:
        print(
            "Error: `claude` CLI not found on PATH. "
            "On Windows ensure claude.cmd or claude.exe is installed and on PATH.",
            file=sys.stderr,
        )
        return None

    try:
        project_commands_dir.mkdir(parents=True, exist_ok=True)
        # Use YAML block scalar to avoid breaking on quotes in description
        indented_desc = "\n  ".join(skill_description.split("\n"))
        command_content = (
            f"---\n"
            f"description: |\n"
            f"  {indented_desc}\n"
            f"---\n\n"
            f"# {skill_name}\n\n"
            f"This skill handles: {skill_description}\n"
        )
        command_file.write_text(command_content, encoding="utf-8")

        cmd = [
            claude_bin,
            "-p", query,
            "--output-format", "stream-json",
            "--verbose",
            "--include-partial-messages",
        ]
        if model:
            cmd.extend(["--model", model])

        # Remove CLAUDECODE env var to allow nesting claude -p inside a
        # Claude Code session. The guard is for interactive terminal conflicts;
        # programmatic subprocess usage is safe.
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=project_root,
            env=env,
        )

        line_queue: "queue.Queue" = queue.Queue()
        reader = threading.Thread(
            target=_stream_reader,
            args=(process.stdout, line_queue),
            daemon=True,
        )
        reader.start()

        triggered = False
        start_time = time.time()
        # Track state for stream event detection
        pending_tool_name = None
        accumulated_json = ""

        try:
            while True:
                elapsed = time.time() - start_time
                if elapsed >= timeout:
                    return triggered or None

                try:
                    item = line_queue.get(timeout=min(1.0, max(0.05, timeout - elapsed)))
                except queue.Empty:
                    continue

                # EOF sentinel from reader thread: ended without an answer
                if item is None:
                    return triggered or None

                # Reader-side exception — surface it when verbose so silent
                # "no trigger" results can be debugged. Council review flagged
                # that swallowing reader errors hides pipe/decode/handle issues.
                if isinstance(item, BaseException):
                    if verbose:
                        print(
                            f"[run_eval] reader thread error for query "
                            f"{query[:60]!r}: {type(item).__name__}: {item}",
                            file=sys.stderr,
                        )
                    return triggered or None

                line = item.strip()
                if not line:
                    continue

                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue

                # Early detection via stream events
                if event.get("type") == "stream_event":
                    se = event.get("event", {})
                    se_type = se.get("type", "")

                    if se_type == "content_block_start":
                        cb = se.get("content_block", {})
                        if cb.get("type") == "tool_use":
                            tool_name = cb.get("name", "")
                            if tool_name in ("Skill", "Read"):
                                pending_tool_name = tool_name
                                accumulated_json = ""
                            else:
                                return False

                    elif se_type == "content_block_delta" and pending_tool_name:
                        delta = se.get("delta", {})
                        if delta.get("type") == "input_json_delta":
                            accumulated_json += delta.get("partial_json", "")
                            if clean_name in accumulated_json:
                                return True

                    elif se_type in ("content_block_stop", "message_stop"):
                        if pending_tool_name:
                            return clean_name in accumulated_json
                        if se_type == "message_stop":
                            return False

                # Fallback: full assistant message
                elif event.get("type") == "assistant":
                    message = event.get("message", {})
                    for content_item in message.get("content", []):
                        if content_item.get("type") != "tool_use":
                            continue
                        tool_name = content_item.get("name", "")
                        tool_input = content_item.get("input", {})
                        if tool_name == "Skill" and clean_name in tool_input.get("skill", ""):
                            triggered = True
                        elif tool_name == "Read" and clean_name in tool_input.get("file_path", ""):
                            triggered = True
                        return triggered

                elif event.get("type") == "result":
                    if event.get("is_error"):
                        return triggered or None
                    return triggered
        finally:
            # Clean up process on any exit path (return, exception, timeout)
            if process.poll() is None:
                process.kill()
                process.wait()
            # Reader drains naturally once stdout closes; bounded join avoids
            # a zombie thread if the stream is wedged.
            reader.join(timeout=1.0)
    finally:
        if command_file.exists():
            command_file.unlink()


def run_eval(
    eval_set: list[dict],
    skill_name: str,
    description: str,
    num_workers: int,
    timeout: int,
    project_root: Path,
    runs_per_query: int = 1,
    trigger_threshold: float = 0.5,
    model: str | None = None,
    verbose: bool = False,
) -> dict:
    """Run the full trigger suite and return results."""
    results = []

    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        future_to_info = {}
        for item in eval_set:
            for run_idx in range(runs_per_query):
                future = executor.submit(
                    run_single_query,
                    item["query"],
                    skill_name,
                    description,
                    timeout,
                    str(project_root),
                    model,
                    verbose,
                )
                future_to_info[future] = (item, run_idx)

        query_triggers: dict[str, list[bool | None]] = {}
        query_items: dict[str, dict] = {}
        for future in as_completed(future_to_info):
            item, _ = future_to_info[future]
            query = item["query"]
            query_items[query] = item
            if query not in query_triggers:
                query_triggers[query] = []
            try:
                query_triggers[query].append(future.result())
            except Exception as e:
                print(f"Warning: query failed: {e}", file=sys.stderr)
                query_triggers[query].append(None)

    errors = sum(1 for runs in query_triggers.values() for t in runs if t is None)
    if errors:
        print(
            f"Warning: {errors} run(s) did not finish (login, usage limit, crash or timeout). "
            "They are left out of the score.",
            file=sys.stderr,
        )
    if query_triggers and not any(t is not None for runs in query_triggers.values() for t in runs):
        raise RuntimeError("No query could be run, so there is no score. Check `claude` login and usage limits.")

    for query, runs in query_triggers.items():
        item = query_items[query]
        triggers = [t for t in runs if t is not None]
        if not triggers:
            continue
        trigger_rate = sum(triggers) / len(triggers)
        should_trigger = item["should_trigger"]
        if should_trigger:
            did_pass = trigger_rate >= trigger_threshold
        else:
            did_pass = trigger_rate < trigger_threshold
        results.append({
            "query": query,
            "should_trigger": should_trigger,
            "trigger_rate": trigger_rate,
            "triggers": sum(triggers),
            "runs": len(triggers),
            "pass": did_pass,
        })

    passed = sum(1 for r in results if r["pass"])
    total = len(results)

    return {
        "skill_name": skill_name,
        "description": description,
        "results": results,
        "summary": {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "errors": errors,
        },
    }


def main():
    # Force UTF-8 on stdout/stderr so Korean log output survives Windows
    # consoles whose default codepage is cp949. Both streams expose
    # `reconfigure` on Python 3.7+, so this is safe as a no-op elsewhere.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    parser = argparse.ArgumentParser(description="Run trigger evaluation for a skill description")
    parser.add_argument("--eval-set", required=True, help="Path to eval set JSON file")
    parser.add_argument("--skill-path", required=True, help="Path to skill directory")
    parser.add_argument("--description", default=None, help="Override description to test")
    parser.add_argument("--num-workers", type=int, default=10, help="Number of parallel workers")
    parser.add_argument("--timeout", type=int, default=30, help="Timeout per query in seconds")
    parser.add_argument("--runs-per-query", type=int, default=3, help="Number of runs per query")
    parser.add_argument("--trigger-threshold", type=float, default=0.5, help="Trigger rate threshold")
    parser.add_argument("--model", default=None, help="Model to use for claude -p (default: user's configured model)")
    parser.add_argument("--verbose", action="store_true", help="Print progress to stderr")
    args = parser.parse_args()

    eval_set = json.loads(Path(args.eval_set).read_text(encoding="utf-8"))
    skill_path = Path(args.skill_path)

    if not (skill_path / "SKILL.md").exists():
        print(f"Error: No SKILL.md found at {skill_path}", file=sys.stderr)
        sys.exit(1)

    name, original_description, content = parse_skill_md(skill_path)
    description = args.description or original_description
    project_root = find_project_root()

    if args.verbose:
        print(f"Evaluating: {description}", file=sys.stderr)

    output = run_eval(
        eval_set=eval_set,
        skill_name=name,
        description=description,
        num_workers=args.num_workers,
        timeout=args.timeout,
        project_root=project_root,
        runs_per_query=args.runs_per_query,
        trigger_threshold=args.trigger_threshold,
        model=args.model,
        verbose=args.verbose,
    )

    if args.verbose:
        summary = output["summary"]
        print(f"Results: {summary['passed']}/{summary['total']} passed", file=sys.stderr)
        for r in output["results"]:
            status = "PASS" if r["pass"] else "FAIL"
            rate_str = f"{r['triggers']}/{r['runs']}"
            print(f"  [{status}] rate={rate_str} expected={r['should_trigger']}: {r['query'][:70]}", file=sys.stderr)

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
