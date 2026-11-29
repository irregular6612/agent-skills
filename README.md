# agent-skills

Claude Code와 Codex에서 쓰는 제 skill·subagent·hook을 골라서 설치하고 골라서 지우는 저장소입니다.

- 내 skill은 `sources/`에 원본 하나만 두고, Claude Code와 Codex가 같은 원본을 symlink로 씁니다.
- 남의 skill은 복사해 두지 않습니다. `catalog.json`에 원작자 repo와 고정 커밋만 적어 두고, 설치할 때 받아 옵니다.

## 설치

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/irregular6612/agent-skills/master/install.sh | bash
```

Windows (PowerShell, 아직 검증 전):

```powershell
irm https://raw.githubusercontent.com/irregular6612/agent-skills/master/install.ps1 | iex
```

저장소를 `~/.agent-skills/repo`에 받은 뒤 선택 화면을 엽니다. 번호(`1 3 5-8`), 패키지 id, 패키지 안의 skill 하나(`k-dense:literature-review`), 프리셋 이름(`mine`, `day`, `night`) 중 무엇이든 입력하면 됩니다.

필요한 것: Python 3.9+ (표준 라이브러리만 씀), git. plugin 항목을 고를 때만 `claude` / `codex` CLI가 필요합니다.

이미 clone한 저장소에서는 `install.py`를 직접 씁니다.

```bash
python3 install.py                                  # 대화형 선택
python3 install.py list                             # 카탈로그와 설치 상태 ([x])
python3 install.py install ditto-writer lost-me     # 골라서 설치
python3 install.py install k-dense:literature-review   # 패키지 안의 skill 하나만
python3 install.py install --preset day             # 프리셋 통째로
python3 install.py sync --mode night                 # 모드를 프리셋과 똑같이 맞춤 (빠진 것 설치, 목록에 없는 것 제거)
python3 install.py uninstall lost-me                # 골라서 제거 (인자 없으면 대화형)
python3 install.py uninstall --all                  # 이 도구가 설치한 것 전부 제거
python3 install.py check [--mode night]             # 설치된 skill이 부르는 대상이 빠졌는지 점검
python3 install.py graph --open                     # 설치된 skill·subagent·MCP 의존성 그래프
python3 install.py skillmap run paper -- claude      # 세부 모드: submodes.json의 paper 세트만 켠 세션
```

자주 쓰는 옵션:
- `--harness claude,codex,hermes`: 설치 대상. 기본값은 이 기기에 있는 쪽입니다.
- `--mode day|night`: 어느 조합에 설치·제거할지. 기본값은 day입니다.
- `--method link|copy`: 기본값은 mac/linux가 link, windows가 copy입니다.
- `--dry-run`: 바꾸지 않고 무엇이 바뀔지만 보여 줍니다.
- `-y`: 확인 질문 없이 진행합니다.

### 프리셋과 낮 / 밤 mode

| 프리셋 | 내용 |
|---|---|
| `mine` | 내 skill과 subagent만 |
| `day` | 내 것 + mattpocock-skills, 디자인·연구·문서 외부 skill, plugin |
| `night` | 내 것 + pstack, document-skills, notebooklm, agent-browser, kordoc (mattpocock-skills 없음) |

각 mode의 구성은 `catalog.json`의 같은 이름 프리셋이 정합니다. 목록을 고친 뒤 `install.py sync --mode <mode>`를 실행하면 그 mode가 목록과 똑같아집니다. plugin·MCP·hook·전역 지침은 모든 mode가 같이 쓰므로 sync가 지우지 않습니다. 열려 있는 세션은 다른 mode의 sync에 영향을 받지 않습니다.

skill·subagent만 mode별로 따로 조합하고, 대화 기록·설정·로그인·plugin·MCP는 `~/.claude`, `~/.codex`를 같이 씁니다. day는 그냥 `claude`, `codex`로 실행하고, night는 `python3 install.py home night claude`가 알려 주는 폴더를 `CLAUDE_CONFIG_DIR`(Codex는 `CODEX_HOME`)로 넘겨 실행합니다.

## 폴더 구조

```text
agent-skills/
├── install.py            # 설치·제거·점검·그래프 CLI (install.sh, install.ps1, setup은 이걸 부르는 진입점)
├── catalog.json          # 패키지 목록: 내 skill 경로, 외부 repo·커밋, 프리셋
├── submodes.json         # `install.py skillmap` 세부 모드(작은 skill 세트) 정의
├── sources/
│   ├── skills/<이름>/    # 내 skill 원본 (SKILL.md + references/, scripts/ …)
│   ├── agents/           # 내 subagent 원본 (<이름>-claude.md, <이름>-codex.toml)
│   └── hooks/{claude,codex}/   # hook 스크립트
├── skillmap/             # 의존성 분석·충돌 점검·LLM 판정·대시보드·세부 모드 (install.py가 import)
│   └── docs/             # LLM 판정 프롬프트(dep-judge.md), 점검 규칙, 대시보드 모양 규칙
├── automation/           # launchd plist (aha 매일 실행, 현재 중지·미등록)
└── tests/                # python3 -m unittest discover -s tests

~/.agent-skills/          # 설치 결과 (저장소 밖)
├── modes/{day,night}/{claude,codex}/{skills,agents}   # mode별 symlink 조합
├── homes/night/          # night 세션용 설정 폴더
├── vendor/               # 외부 repo를 커밋별로 받아 둔 곳
├── state.json            # 설치 기록 (uninstall은 여기 적힌 것만 지움)
├── backups/              # 설치 전에 있던 파일
└── graph.html            # 의존성 그래프
```

## 내 skill

| 패키지 | 대상 | 하는 일 |
|---|---|---|
| `ditto-writer` | claude + codex | 내가 쓴 글로 만든 문체 프로필로 글을 다시 쓴다. 매 라운드 새 블라인드 리뷰어가 판정한다. |
| `lost-me` | claude + codex | 학술 초안을 격리된 독자 셋(학술·읽힘·사람다움)이 읽고 막힌 지점을 짚으면, writer가 그 지점만 보고 다시 쓴다. subagent 5개 포함. |
| `iterative-academic-writer` | claude + codex | 논문 섹션·제안서·SoP를 원칙 기반 평가와 할루시네이션 검사로 반복 개선한다. subagent `academic-reviewer` 포함. |
| `paper-readability-review` | claude + codex | 논문 PDF를 독립 에이전트 둘(가독성 10개 기준, 학회·저널 리뷰어)이 평가해 마진 카드가 붙은 리뷰 PDF를 만든다. 블라인드 모드는 이력 없는 `claude -p` 세션에 PDF만 주고 심사와 rebuttal 재판정을 받는다. |
| `paper-radar` | claude + codex | 관심 트랙별로 새 논문을 모아 중복을 거르고 학습 가치로 순위를 매긴 digest를 남긴다. |
| `paper-driller` | claude + codex | 논문 1편으로 5,000자 이내의 동반 노트(general-v2)를 핵심 도표와 함께 만든다. |
| `paper-understand` | claude + codex | 논문 1편을 질문·응답으로 가르치는 다회차 튜터. 학습 상태를 저장해 다음 세션에 이어 간다. |
| `paper-banana` | claude + codex | 논문 텍스트로 methodology diagram, 통계 plot, 구조도를 생성·평가한다 (PaperBanana 엔진 v0.3.0 포함). Gemini·OpenAI API 외에 Claude·ChatGPT 요금제(`claude_code`, `codex`, `codex_imagen`)로도 돌리고, 에이전트마다 provider를 섞을 수 있다. |
| `research-deck` | claude + codex | 논문 여러 편으로 RQ 중심 서사의 발표 덱(.pptx)과 슬라이드별 대본을 만든다. |
| `latex-publication` | claude + codex | 한글 LaTeX 셋업, MD→TeX 주입, PDF 빌드, 섹션 분리, Overleaf push. subagent 3개 포함. |
| `research-proposal` | claude + codex | 연구 아이디어를 선행 연구·가설·실험 설계·일정이 있는 연구 계획서로 발전시킨다. |
| `weekly-report-writer` | claude + codex | 프로젝트의 git 변경을 분석해 학술 형식 주간 연구 보고서를 쓴다. |
| `autoresearch` | claude + codex | 변수 하나씩 바꾸고 측정해 유지·되돌리기를 반복하는 자동 실험 루프. |
| `aha` | claude + codex | 깨달은 것 하나를 gbrain의 개념 페이지(`concepts/`)에 맥락·원래 이해와 함께 기록한다. 블로그 글은 요청할 때만 쓴다. |
| `book-qa-note` | claude + codex | 책을 문답으로 배우는 Obsidian 책 노트를 만들고 문답 기록을 갱신한다. |
| `vault-wiki` | claude + codex + hermes | 내 Obsidian vault를 LLM Wiki로 운영하는 진입점. |
| `korean-scholarship-search` | claude + codex | 한국장학재단·대학·재단·기업의 장학금 공고를 찾는다. |
| `gist-library-room-booking` | claude + codex | GIST 중앙도서관 스터디룸·강의실 빈 방을 찾고 예약한다. |
| `aside-browser` | claude + codex | 로그인된 개인 계정 작업을 Aside CLI로 처리한다 (`aside` CLI 필요). |
| `lab-claude` | hermes | 공부·연구 작업을 연구실 Claude Code 계정에 헤드리스로 맡기고 결과를 받아 온다. |
| `blog-publish` | hermes | `publish: ready` 논문 노트와 그림만 커밋 하나로 블로그에 올린다. |

## 내 subagent · hook

| 패키지 | 대상 | 포함 |
|---|---|---|
| `dev-agents` | claude + codex | code-reviewer, debugger, security-reviewer, test-writer (`autopilot-code` 세부 모드가 씀) |
| `research-agents` | claude + codex | report-planner, report-reviewer (`weekly-report-writer`가 부름) |
| `juhyeon-hooks` | claude + codex | hook 스크립트를 링크하고 `~/.claude/settings.json`에 PostToolUse 논문 노트 검사기를 등록한다. |

## 출처와 수정 내역

다른 저장소에서 가져온 내 skill·subagent입니다. 버전은 가져올 때 기준이 된 upstream 커밋(또는 태그)입니다. 표에 없는 것은 직접 만든 것입니다.

| 패키지 | 출처 (버전) | 라이선스 | 우리가 바꾼 것 |
|---|---|---|---|
| `paper-banana` | 엔진: [llmsresearch/paperbanana](https://github.com/llmsresearch/paperbanana) `v0.3.0` (2026-06-12). SKILL.md는 [iamseungpil/claude-for-dslab](https://github.com/iamseungpil/claude-for-dslab) `skills/paper-banana` (`caaf816`, 2026-04-23)와 일부 겹침 | 엔진 MIT | 에이전트 슬롯별 모델 지정과 Gemini 등급표, 슬롯 값 `provider:model`로 provider 섞기, `codex`·`codex_imagen` provider 추가, `claude_code` provider를 사용자 설정·MCP 없이 격리, 이미지 기본값 `gemini-3-pro-image`, `show-config`에 슬롯별 provider 표시. 엔진은 런타임 파일만 snapshot (자세히는 skill의 "출처와 로컬 수정") |
| `latex-publication` | claude-for-dslab `skills/academic-latex-pipeline` + `skills/latex-project-manager` (`2f85afa`, 2026-03-06). 함께 합친 `latex-korean-setup`은 출처 불명 | 선언 없음 | 세 skill을 서브커맨드 5개(`:setup`, `:inject`, `:build`, `:structure`, `:push`)로 통합. `build_template.py`는 `build_legacy.py`로 그대로 두고 감쌈. 한글(kotex/xeCJK) 셋업, MD→TeX 주입 파이프라인과 subagent 3개, Overleaf 호환 참고 추가 |
| `iterative-academic-writer` | claude-for-dslab `skills/iterative-academic-writer` (`185cccb`, 2026-01-07) → 이후 `iterative-academic-writing` (`497b3db`~`47e7164`). 정확한 기준 커밋은 확인 못 함 | 선언 없음 | 한국어로 다시 씀, 문서 종류를 먼저 정하는 Pre-Phase 0, Critic·Fact-Checker를 격리된 병렬 subagent로, 25개 원칙과 Insight Narrative Score, SoP·제안서 가이드, `evals/` 점검 스크립트 (변경 이력은 git log) |
| `paper-readability-review` | claude-for-dslab `skills/paper-readability-review` (`1294d1d`, 2026-04-28) | 선언 없음 | 근거 층위 추가, 가독성·학회 리뷰를 격리된 두 에이전트로 분리(10개 기준 100점), 여러 학회 리뷰를 한 PDF에, 선택 심층 분석 절, 블라인드 `claude -p` 모드 통합 |
| `weekly-report-writer` | claude-for-dslab `skills/weekly-report-writer` (`0dcc1b7`, 2026-01-06) | 선언 없음 | Claude Code·Codex 겸용 절 추가 (`CLAUDE.md`→`AGENTS.md`, Task 도구 호출 표현 일반화) |
| `korean-scholarship-search` | [NomaDamas/k-skill](https://github.com/NomaDamas/k-skill) `korean-scholarship-search/` (`68e6829`, 2026-04-18) | MIT | 없음 (원본 그대로) |
| `aside-browser` | Aside CLI 공식 entry skill (frontmatter `version: 5`, Aside CLI 1.26.1126.1735) | 표기 없음 | 없음. Aside 업데이터가 파일을 다시 씀 |
| `autoresearch` | 아이디어만 [karpathy/autoresearch](https://github.com/karpathy/autoresearch)에서 가져옴. 본문은 직접 씀 | - | LLM 학습 전용 요소를 빼고 일반 실험 루프로 확장 (노이즈 기준선, 5가지 계약, `.experiments/` 실행 폴더, 실패 분류, `ledger.py`). 경위는 skill의 `README.md` |
| `dev-agents` | code-reviewer (`0dcc1b7`), debugger (`c8389ad`) ← claude-for-dslab, 2026-01. security-reviewer, test-writer는 직접 만듦 | 선언 없음 | 모델 `opus`→`sonnet`, `color` 제거, iterative-code-loop용 Output Contract 블록 추가 |
| `research-agents` | report-planner (`214c6ab`), report-reviewer (`0dcc1b7`) ← claude-for-dslab | 선언 없음 | frontmatter 구분자만 바꿈 |
| `iterative-academic-writer`의 `academic-reviewer` | claude-for-dslab academic-reviewer (`185cccb`, 2026-01-07) | 선언 없음 | 전면 재작성 (26줄 계약형 지시문) |

- paper-banana 엔진 갱신 절차: upstream을 clone해 새 태그 위에 위 로컬 수정을 다시 얹고, upstream 테스트 전체와 `engine/tests/test_local_vlm_targets.py`를 돌립니다. v0.3.0에서는 upstream 자체 실패 7건(환경 의존)이 수정 전후 같았습니다. snapshot에는 `paperbanana/ mcp_server/ prompts/ data/ configs/ pyproject.toml server.json LICENSE README.md .env.example`만 넣고, `uv lock` 뒤 `uv sync --extra mcp --extra pdf`로 실행 환경을 다시 만듭니다.
- 이력은 git으로 관리합니다. 각 skill의 SKILL.md에는 실행에 필요한 내용만 둡니다.
- claude-for-dslab 저장소에는 LICENSE 파일이 없습니다. 이 저장소를 공개 배포 기준으로 쓸 때는 원작자에게 사용 조건을 확인하는 것이 안전합니다.
- 직접 만든 것: aha, blog-publish, book-qa-note, ditto-writer, gist-library-room-booking, lab-claude, lost-me(+subagent 5개), paper-driller, paper-radar, paper-understand, research-deck, research-proposal, vault-wiki, latex-publication의 subagent 3개. 각 skill 파일과 위 upstream들, 설치된 외부 저장소 16개를 비교해 겹치는 내용을 찾지 못한 것을 근거로 했습니다.

## 외부 skill (원작자 repo에서 고정 커밋으로 받아 옴)

| 패키지 | 원작자 repo | 커밋 | 라이선스 | 포함 skill |
|---|---|---|---|---|
| `taste-skill` | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | `84ff339` | MIT | brandkit, design-taste-frontend, full-output-enforcement, image-to-code, industrial-brutalist-ui, minimalist-ui, redesign-existing-projects, gpt-taste, high-end-visual-design, imagegen-frontend-web, stitch-design-taste |
| `k-dense` | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | `a25cf9e` | MIT | autoskill, citation-management, latex-posters, literature-review, markdown-mermaid-writing, pptx-posters, research-grants, scientific-schematics, scientific-slides |
| `pstack` | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack) | `ae5650f` | MIT | `pstack/skills/` 전부 + subagent `poteto-agent`, `comment-sicko`. night 전용 |
| `mattpocock-skills` | [mattpocock/skills](https://github.com/mattpocock/skills) | `4ae2317` | MIT | `skills/engineering/` 전부 + grill-me, grilling, handoff, teach, to-questionnaire, wait-what, writing-for-agents. day 전용 |
| `superpowers` | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1` | MIT | `skills/` 전부 |
| `cloudflare-skills` | [cloudflare/skills](https://github.com/cloudflare/skills) | `1a33048` | Apache-2.0 | `skills/` 전부 |
| `document-skills` | [anthropics/skills](https://github.com/anthropics/skills) | `ca45fc4` | Anthropic (upstream LICENSE.txt) | docx, pdf, pptx, xlsx |
| `claude-official-skills` | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | `a7ba5b9` | Apache-2.0 | frontend-design, skill-creator, claude-automation-recommender |
| `notebooklm` | [teng-lin/notebooklm-py](https://github.com/teng-lin/notebooklm-py) | `7db1000` | MIT | notebooklm |
| `eli5` | [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5) | `a766623` | MIT | eli5 |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) | `773fb2c` | MIT | find-skills |
| `agent-browser` | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | `5868f7c` | Apache-2.0 | agent-browser (`npm install -g agent-browser && agent-browser install` 필요) |
| `kordoc` | [chrisryugj/kordoc](https://github.com/chrisryugj/kordoc) | `6c17bf1` | MIT | kordoc (.hwp/.hwpx 읽기·쓰기, Node.js 20+ 필요) |
| `rea` | [morluto/rea](https://github.com/morluto/rea) | `144843c` | MIT | reverse-engineer-anything + `rea` MCP 서버 (`npm install --global rea-agents` 필요) |
| `karpathy-guidelines` | [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) | `2c60614` | unspecified upstream | CLAUDE.md → 전역 지침 |

외부 skill은 원본을 고치지 않고 설치합니다. 예외는 두 가지입니다. skills 폴더 밖을 가리키는 링크는 받은 파일의 절대 경로로 바꾼 사본(`~/.agent-skills/overlays/rebased/`)으로 설치하고(pstack), Codex에서 저절로 불리지 않게 할 skill은 `agents/openai.yaml`에 `allow_implicit_invocation: false`를 덧씌운 사본으로 설치합니다. 외부 skill과 plugin의 저작권과 라이선스는 각 원작자에게 있습니다. `document-skills`는 이 저장소에 포함하지 않고, 설치하는 기기에서 Anthropic repo로부터 직접 받습니다.

## 외부 plugin (claude CLI로 설치)

MCP 서버, hook, plugin 전용 런타임이 꼭 필요한 것만 plugin으로 설치합니다.

| 패키지 | 하는 일 | marketplace |
|---|---|---|
| `understand-anything` | 코드베이스 지식 그래프와 대시보드 | [Lum1104/Understand-Anything](https://github.com/Lum1104/Understand-Anything) |
| `context7` | 최신 라이브러리 문서 MCP | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `code-review` | PR 리뷰 `/code-review` 명령 | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `ralph-loop` | Ralph loop 명령 + Stop hook | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `learning-output-style` | Learning 출력 스타일 (SessionStart hook) | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `cloudflare-mcp` | Cloudflare API·문서·바인딩 MCP 서버 | [cloudflare/skills](https://github.com/cloudflare/skills) |
