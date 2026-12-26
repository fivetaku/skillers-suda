# Changelog

## 1.6.3 — 2026-12-27
- **채점기(`run_eval.py`)가 여러 시험을 함께 돌리면 스킬이 거의 불리지 않던 문제 수정.** 시험들이 한 폴더를 같이 써서 같은 스킬의 사본이 여러 개 보였고, 그러면 Claude가 어느 것도 부르지 않았다. 이제 시험마다 새 임시 폴더를 만들어 쓰고 끝나면 지운다. Sonnet으로 불려야 하는 질문을 재면 한 폴더에서 여섯 개씩 0/12, 폴더를 나누면 17/18이었다. 빈 폴더에서 돌므로 프로젝트의 CLAUDE.md와 프로젝트 스킬은 함께 실리지 않는다. 시험 대화는 기록에 남기지 않는다.
- **맥에 기본으로 들어 있는 파이썬 3.9에서 채점기와 결과 보기 화면이 시작하자마자 멈추던 문제 수정.**
- **윈도우 Git Bash에서 스킬 검사·묶기·점수 모으기·결과 보기가 결과를 찍다가 멈추던 문제 수정.** 한글 윈도우에서는 `✓`·`—`·이모지에서, 영어 윈도우에서는 한글에서 멈췄다(클로드의 Bash 도구는 윈도우 파이썬의 출력 방식을 정해 주지 않는다). 이제 입출력과 파일을 늘 UTF-8로 읽고 쓴다.
- **문구 다듬기(`run_loop.py`, `improve_description.py`)가 새 모델에서 첫 호출부터 거절되던 문제 수정.** 새 모델이 받지 않는 옛 설정으로 API를 불렀다. 이제 로그인된 `claude`에게 묻는다. API 키와 `anthropic` 패키지가 필요 없다. 새 문구를 받지 못하면 앞 회차의 점수를 남기고 `improve_failed`로 끝낸다.
- **점수 모으기(`aggregate_benchmark.py`)가 채점 결과를 하나도 못 찾고도 성공으로 끝나던 문제 수정.** 설명글이 안내한 저장 위치(`with_skill/`)를 읽지 못했다. 이제 그 위치도 읽고, 정말 하나도 없으면 오류로 끝난다. 한쪽만 채점됐으면 없는 쪽을 0점으로 치지 않고 차이를 비워 둔다. 결과 보기는 여러 번 돌린 폴더(`run-1/`)에서도 질문을 찾는다.
- 설명글의 점수 모으기·결과 보기·문구 다듬기·묶기 명령이 작업 폴더에서 그대로 쳐도 되게 고쳤다. 맥에 없는 `python` 대신 `python3`을 쓴다.

## 1.6.2 — 2026-12-27
- **채점기(`run_eval.py`)가 돌지 못한 시험까지 점수에 넣던 문제 수정.** 로그인이 풀렸거나 사용 한도에 걸렸거나 중간에 꺼진 실행을 "스킬이 불리지 않음"으로 세어, 불리면 안 되는 질문이 모두 통과로 나왔다. 이제 그런 실행은 점수에서 빼고 몇 번인지 `errors`에 적으며, 하나도 돌지 못했으면 점수를 내지 않고 멈춘다.
- **설명을 되풀이해 고치는 도구(`run_loop.py`)가 돌지 못한 질문을 두고 "모두 통과"로 끝내던 문제 수정.** 이제 `incomplete`로 멈추고 돌지 못한 질문 수를 `best_not_run`에 적는다. 도중 회차에 하나도 돌지 못하면 앞 회차의 기록을 남기고 `eval_failed`로 끝낸다. 결과 화면에서 돌지 못한 칸은 틀림이 아니라 `–`로 보인다.
- **작업 폴더의 파이썬 파일을 첫 실행 설정이 실행하던 문제 수정.** `setup.sh`가 파이썬을 `-I -X utf8`로 띄워 작업 폴더의 `json.py` 같은 파일을 부르지 않는다.

## 1.6.1 — 2026-11-23
- **Codex에서 방향 확인을 건너뛰던 문제 수정.** Codex 격리 실측에서 4관점 토론 뒤 방향 확인(Phase B Step 4)을 묻지 않고 파일 생성까지 가거나, `request_user_input_async`가 바로 반환되자 답을 기다리지 않고 진행하는 경우가 있었다(6회 중 3회). Step 4와 Phase D 확인(Q6)에 "답을 받기 전에는 다음 Phase로 넘어가지 않는다"를 적고, `references/codex.md`에 멈춤 지점(질문 도구를 부른 뒤 턴을 끝낸다)을 추가했다.

## 1.6.0 — 2026-11-23
- **Codex에서도 같은 스킬로 동작.** 인터랙티브 메뉴·분석 모드 절차를 SKILL.md로 옮기고 명령은 얇게 정리. Codex용 `references/codex.md`(질문 도구 4단계, 서브에이전트, 만든 스킬 저장 위치) 추가.

## 1.5.0 — 2026-11-22
- Upper-bound-only length check
- What+when description check
- Brief-style agent template

## 1.4.7 — 2026-10-14
- **gptaku-core routing tuned.** Adjusted keywords and exclusions in `routing.json` against false matches found in real conversations. Takes effect together with gptaku-core 0.1.1.

## 1.4.6 — 2026-10-13
- **Routed through gptaku-core.** Declares `gptaku-core` as a dependency and adds `routing.json`, so requests that match this plugin's skills are pointed to them before Claude handles the work itself or reaches for native tools. Existing users: run `/reload-plugins` after updating, or reinstall the plugin, so gptaku-core gets installed. Opt out with `GPTAKU_ROUTER=off`.

## 1.4.5 — 2026-08-24

- **Fix: first-run setup could wipe `settings.json`** — if the file was corrupted or contained comments (JSONC), the shared update-notifier installer re-wrote it as an empty object plus the hook, silently destroying all user settings. It now refuses to write when parsing fails and writes atomically (tmp + rename). Marketplace-wide propagation of the fix found in the ddiring v0.1.1 external review; reproduction-verified.

## 1.4.3 — 2026-06-21

- The GitHub-star prompt is shown in the user's current language; on a fresh session with no language signal yet, it falls back to the language detected from your recent Claude sessions (else English).
- GitHub star is now **opt-in** — on first run the command asks once via AskUserQuestion (`네, ⭐ 눌러주기` / `아니요`) instead of auto-starring. The star logic moved into `setup.sh` and records the choice (`~/.gptaku-setup/<plugin>.star.json`) so it never re-asks. `setup.sh` no longer stars anything automatically.

## [1.3.4] - 2026-06-05

### Added
- SKILL.md 작성 원칙 6번 — 규율형(Discipline) 스킬 생성 시 합리화 차단 장치 4종(Iron Law + Excuse→Reality 표 + Red Flags + Spirit vs Letter) 필수. 기법형(번역·포맷)엔 넣지 않는 가드 포함.
- `references/writing-style-guide.md` §6 신설 — 규율형/기법형 판별 기준 + 합리화 차단 장치 작성 템플릿.

### Why
obra/superpowers `writing-skills`의 "Bulletproofing Skills Against Rationalization" 패턴 도입.
LLM은 압박 시 규칙의 루프홀을 찾으므로 규율형 규칙은 실행 시점 합리화 차단 장치가 필요. 단 기법형 스킬엔 토큰 낭비라 조건부 적용.

## [1.3.3] - 2026-05-04

### Changed
- `references/personas.md`: 카탈로그(메뉴)에서 **동적 생성 가이드 + 참고 예시**로 프레이밍 전환
  - 도메인 7개 enum 라벨 → 패턴 학습용 예시
  - "동적 생성 절차" 섹션 강조 (4 차원 매핑 + Step 1-4)
  - "이 문서를 메뉴로 사용 금지" 명시 — 카탈로그 fossil 재발 방지
- SKILL.md "4명의 전문가" 섹션 — 사용 안내를 "선택/대체"에서 "예시 학습 후 즉석 정의"로 변경

### Why
v1.3.2의 personas.md 7 도메인 enum이 새 fossil 패턴이 됨 (insane-search R3 No-Site-Name Rule 위반).
사용자 지적: "카탈로그에 있는 도메인이 아니면 못 쓰는 도구가 됨" → 예시 + 동적 생성으로 전환.

## [1.3.2] - 2026-05-04

### Added
- `references/personas.md` 신설 — 도메인별 4 페르소나 카탈로그 (기본/헬스케어/이커머스/보안/데이터/교육/콘텐츠 7 도메인)

### Changed
- SKILL.md "4명의 전문가" 섹션 — 인원수 4 floor는 검증 다중성 본질로 유지, 페르소나 정의는 도메인별 가변 명시
- 사용자 패턴 적용: Schema(개수) 보존 + Content(정의) 자유

### Preserved
- 4 페르소나 병렬 스폰 (검증 다중성)
- AskUserQuestion 호출 강제 (parser contract)
- frontmatter 형식 (Claude Code 다운스트림 호환)
- 단어 수 ceiling 1,500-2,000 (인지 부하 가드)

## [1.3.1] - 2026-04-17

### Fixed
- Windows/PowerShell 호환성 — `select.select()` 파이프 사용으로 인한 `WinError 10038` 크래시 해결. Phase F/G/H (eval, 반복 개선, description 최적화)가 Windows에서 정상 동작.
- UTF-8 멀티바이트 청크 경계 안전 처리 — `codecs.IncrementalDecoder` 도입으로 한글 등이 8KB 경계에서 잘려도 손상 없음.
- EOF 직전 newline 없는 마지막 JSON 이벤트 누락 방지.
- 전 스크립트 `read_text`/`write_text`/`open()`에 `encoding="utf-8"` 명시 — Windows 기본 cp949 회피.
- `shutil.which("claude")` 사전 해상 — PowerShell 환경의 `.cmd`/`.exe` 자동 탐색.
- `stdout`/`stderr` UTF-8 재설정 — Windows 콘솔 한글 로그 깨짐 방지.

### Changed
- reader thread 예외를 `--verbose` 모드에서 stderr로 노출 (silent failure 제거).
- `validate-skill.sh`에 deprecation 경고 — 다음 릴리스에서 제거 예정. `validate-skill.js` 또는 `verify-skill.py` 사용 권장.
- script-templates.md 언어 기본값을 Python으로 명시 (크로스플랫폼).
- SKILL.md Phase E-verify/F에 PowerShell 변환 주석 추가.

## [1.3.0] - 2026-03-18

### Changed
- Phase B 4인 토론 에이전트 모델 haiku → sonnet — 토론 품질 향상

## [1.2.0] - 2026-03-15

### Added
- agent-templates.md: Identity 4요소 (역할/성격/기억/경험), Critical Rules ("[가치]-First"), Success Metrics, Deliverable 템플릿, Communication Style 추가
- agent-templates.md: L1/L2/L3 에이전트 품질 등급 체계 정의
- agent-templates.md: frontmatter 확장 필드 (vibe, source, recommended-for, team-compatible)
- verify_agent.py: identity_section, success_metrics, critical_rules, description_pushy 검증 4종 추가

### Fixed
- Phase D AskUserQuestion markdown collapse ("N lines hidden") 문제 해결 — 텍스트 출력 → 간단 확인 분리

## [1.1.0] - 2026-03-13

### Added
- 에이전트 연동 강화 — kkirikkiri 팀 빌더와의 호환성 개선
- eval 품질 메트릭 추가

## [1.0.0] - 2026-03-06

### Added
- Anthropic skill-creator 통합 — eval/benchmark/description 최적화 기능 원스톱 제공
- Phase A: 대화 컨텍스트 추출 — 기존 대화에서 워크플로우 자동 추출
- Phase B: MCP 추천 — 전문가 에이전트가 `references/mcp-catalog.md` 기반으로 적합한 MCP 서버 추천
- Phase F: 자동 eval 실행 + 벤치마크 — subagent 병렬 실행, baseline 비교, grading, aggregate_benchmark, eval-viewer
- Phase G: 반복 개선 — 피드백 기반 수정 + 일반화 원칙 + 반복 코드 번들 + blind comparison
- Phase H: Description 최적화 — eval 쿼리 20개 → eval_review.html 리뷰 → run_loop.py (train/test 분할) → best_description 적용
- Phase I: 패키징 — package_skill.py로 .skill 파일 생성
- Scripts 9개 (skill-creator에서 복사): run_eval.py, run_loop.py, utils.py, aggregate_benchmark.py, generate_report.py, improve_description.py, package_skill.py, quick_validate.py
- Agents 3개: grader.md, comparator.md, analyzer.md (eval 채점/비교/분석)
- Eval-viewer: generate_review.py + viewer.html (브라우저 기반 eval 결과 리뷰)
- Assets: eval_review.html (description 최적화용 eval 쿼리 리뷰 템플릿)
- References: schemas.md (JSON 스키마), mcp-catalog.md (MCP 서버 카탈로그), improvement-principles.md (개선 원칙), trigger-mechanism.md (트리거 메커니즘)
- THIRD_PARTY_LICENSES (Apache 2.0, Anthropic skill-creator)

### Changed
- Phase D: eval 시나리오를 evals.json 형식으로 강화 (should-trigger / should-not-trigger, 현실적 프롬프트)
- Phase E: Description 작성을 Pushy 전략으로 변경 (undertrigger 방지), Why 설명 우선 원칙
- AI 행동 규칙: eval 자동 실행, description 최적화, 일반화 원칙, 반복 코드 번들 추가

### Removed
- Phase E의 description 후보 2-3개 비교 방식 (run_loop.py 자동 최적화로 대체)

## [0.7.0] - 2026-03-06

### Added
- Description 최적화 — SKILL.md 생성 후 description 후보 2-3개 생성 → 평가 기준(커버리지, 구체성, 간결성)으로 비교 → 최적 선택
- Degrees of Freedom — Phase D에서 고정/가변 요소 식별, 가변 요소는 Settings 섹션에 기본값 + 변경 방법 명시
- SKILL.md 템플릿에 Settings 섹션 추가 (가변 요소 있을 때만)

### Changed
- Phase D: 자유도 식별 단계 추가
- Phase E: description 최적화 절차 추가
- AI 행동 규칙에 description 최적화, 자유도 식별 필수 규칙 추가

## [0.6.0] - 2026-03-05

### Added
- Eval 기준 정의 — Phase D에서 워크플로우와 함께 eval 시나리오(정상 2-3개 + 엣지 1-2개) 정의
- 자동 검증 스크립트 (`scripts/verify-skill.py`) — frontmatter, writing style, word count, references 자동 체크
- Phase E-verify 단계 신설 — 파일 생성 직후 자동 검증, FAIL 시 자동 수정 후 재검증
- `references/eval-guide.md` — Eval 방법론 레퍼런스 (시나리오 정의, 검증 항목, 자동 수정 규칙)

### Changed
- Phase D: 워크플로우 확인에 eval 시나리오 포함
- Phase F: eval 시나리오 기반 구조적 테스트로 개선
- AI 행동 규칙에 eval 정의 필수, verify-skill.py 실행 필수 추가

## [0.5.0] - 2026-03-05

### Added
- Writing Style 가이드 통합 — SKILL.md 생성 시 imperative form, third-person description 강제
- Concise 원칙 적용 — 본문 1,500-2,000 단어 기준 (기존 2,000-3,000에서 조정)
- assets/ 폴더 지원 — 템플릿, 이미지, 폰트 등 출력용 파일 분리
- references/writing-style-guide.md — 작성 규칙 + 검증 체크리스트 레퍼런스
- Description 품질 기준 — trigger phrase 3-5개, 한/영 혼합, third-person 형식

### Changed
- Phase E 파일 구조에 assets/ 추가
- SKILL.md 생성 템플릿에 Writing Style 규칙 + Assets 섹션 추가
- AI 행동 규칙에 writing style, assets 활용, concise 원칙 명시

## [0.2.3] - 2026-03-02

### Fixed
- AskUserQuestion 도구 호출 보장을 위한 SKILL.md 전면 개선 (7가지 근본 원인 해결)
  - 실행 앵커 강화: "WHEN TRIGGERED" 섹션을 구체적 실행 지시서로 교체
  - 모든 AskUserQuestion 블록에 "EXECUTE:" 명령형 키워드 적용 (Phase A/B/C/D/F)
  - Phase C "예시 JSON" 표현 제거 → "EXECUTE:" 패턴으로 교체
  - Phase D "먼저 텍스트로 보여줍니다" 제거 → markdown 프리뷰로 대체
  - 질문 규칙 테이블의 부정형 지시 → 긍정형 "EXECUTE:" 참조로 변경

## [0.2.2] - 2026-03-02

### Fixed
- Command file 실행 섹션: "스킬 위치:" 정보 제공 → 명시적 Read 지시로 변경
  - SKILL.md + interview-guide.md 파일을 반드시 Read하도록 번호 리스트 추가
  - AskUserQuestion 도구 호출 필수 규칙 명시
  - 이 변경으로 SKILL.md가 로드되지 않아 AskUserQuestion이 텍스트로 출력되던 문제 해결

## [0.2.1] - 2026-03-02

### Fixed
- AskUserQuestion pseudo-code 5개를 JSON 형식으로 전환 — 도구 호출 보장

## [0.2.0] - 2026-03-02

### Changed
- 4명 페르소나 시뮬레이션 → Agent Team 아키텍처로 전면 재설계
- Phase B에서 4개 에이전트를 Agent 도구로 실제 병렬 스폰
- interview-guide.md를 Agent Team 방식으로 재작성

## [0.1.0] - 2026-03-01

### Added
- Phase 1 MVP 구현
- 4명 페르소나 인터뷰 시스템 (기획자/사용자/전문가/검수자)
- 6가지 워크플로우 단계 타입 (prompt/script/api_mcp/rag/review/generate)
- 컴포넌트 타입 자동 판단 (스킬/에이전트/커맨드)
- SKILL.md + scripts/ + references/ 자동 생성
- AskUserQuestion 반복 고도화
- 테스트 설계 + 피드백 루프
- /skillers-suda 슬래시 커맨드
- validate-skill.sh 검증 스크립트
- 5개 레퍼런스 문서 (progressive disclosure)
