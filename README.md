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
| `paper-banana` | claude + codex | 논문 텍스트로 methodology diagram, 통계 plot, 구조도를 생성·평가한다 (PaperBanana 엔진 포함). |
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
| `dev-agents` | claude + codex | code-reviewer, debugger, code-cleanup-optimizer, modular-code-architect, security-reviewer, task-planner-analyzer, test-writer, execution-logger, spec-bridge (spec-bridge는 claude만) |
| `research-agents` | claude + codex | experiment-interpreter, experiment-verifier, academic-planner, academic-writing-assistant, report-planner, report-reviewer, dslab-academic-reviewer (claude만) |
| `portfolio-agents` | codex | 주식 포트폴리오 분석 역할: chart, fundamentals, news |
| `juhyeon-hooks` | claude + codex | hook 스크립트를 링크하고 `~/.claude/settings.json`에 PostToolUse 논문 노트 검사기를 등록한다. |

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

외부 skill과 plugin의 저작권과 라이선스는 각 원작자에게 있습니다. `document-skills`는 이 저장소에 포함하지 않고, 설치하는 기기에서 Anthropic repo로부터 직접 받습니다.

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
