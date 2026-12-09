# agent-skills

`agent-skills`는 Claude Code와 Codex에서 쓰는 개인 스킬과 서브에이전트를 모은 저장소입니다. 스킬은 논문 읽기처럼 반복하는 일의 절차를 담고, 서브에이전트는 코드 리뷰처럼 따로 맡길 일을 담당합니다. 함께 제공하는 설치기로 필요한 항목을 골라 설치하고, 지우고, 연결 상태를 점검할 수 있습니다. 낮과 밤에 쓸 조합도 `day`와 `night`로 나눠 둘 수 있습니다.

## 왜 만들었나요?

Claude Code와 Codex에서 같은 스킬을 쓸 때 원본 한 곳만 고치면 됩니다. 두 도구가 같은 폴더를 가리키도록 설치할 수 있기 때문입니다.

- **외부 스킬의 버전을 고정합니다.** 이 저장소에는 원작자의 저장소 주소와 커밋(특정 시점의 버전을 가리키는 값)을 기록합니다. 설치할 때 그 버전에서 필요한 파일을 받습니다.
- **작업에 맞춰 조합을 바꿉니다.** 낮에는 개발·디자인 도구를 두루 쓰고, 밤에는 다른 개발 스킬을 쓰는 식입니다. 한쪽을 지우지 않고도 다른 조합으로 세션을 열 수 있습니다.
- **빠진 연결을 찾습니다.** 어떤 스킬이 다른 스킬을 호출한다면 둘 사이에 의존성이 있습니다. 설치기는 필요한 대상이 같은 환경에 있는지 점검합니다.

## 설치기에 나오는 용어

설치할 때는 무엇을 쓸지, 어느 도구에서 쓸지, 어떤 조합에 넣을지를 고릅니다.

- **스킬(skill)**은 에이전트가 작업할 때 읽는 폴더입니다. 작업 지침은 `SKILL.md`에 쓰고, 필요하면 스크립트나 참고 자료도 함께 둡니다.
- **서브에이전트(subagent)**는 주 에이전트에게 일을 받아 정해진 역할을 수행합니다. 예를 들어 `weekly-report-writer`는 보고서 기획과 검토를 각각 다른 서브에이전트에 맡깁니다.
- **하네스(harness)**는 스킬이나 서브에이전트를 실행하는 도구입니다. 설치기는 Claude Code(`claude`), Codex(`codex`), Hermes(`hermes`)를 구분합니다.
- **패키지(package)**는 설치할 때 이름으로 고르는 단위입니다. 스킬 하나일 수도 있고, 스킬과 그 스킬이 부르는 서브에이전트를 묶은 것일 수도 있습니다.
- **프리셋(preset)**은 함께 설치할 패키지 목록에 붙인 이름입니다. 목록은 `catalog.json`에서 정합니다.
- **모드(mode)**는 Claude Code와 Codex가 세션에서 읽을 조합입니다. 각 모드(`day`, `night`)에는 패키지를 따로 추가하거나 뺄 수 있습니다.
- **세부 모드(sub-mode)**는 한 모드에 설치된 항목 중 한 작업에 쓸 것만 모은 조합입니다. `submodes.json`에서 조합을 정하고 `install.py skillmap`으로 실행합니다.
- **동기화(sync)**는 모드의 설치 목록을 같은 이름의 프리셋에 맞추는 작업입니다. 빠진 패키지를 설치하고, 목록에서 빠진 모드별 패키지를 제거합니다.
- **심볼릭 링크(symlink)**는 다른 경로의 파일이나 폴더를 가리킵니다. 링크 방식으로 설치하면 여러 세션에서 같은 스킬 원본을 읽습니다.

## 원본이 세션에 연결되는 과정

설치기는 내 스킬은 저장소의 `sources/`에서 찾고, 외부 스킬은 `~/.agent-skills/vendor/`에 받습니다. 링크 방식에서는 원하는 모드의 폴더에 원본을 가리키는 링크를 만듭니다. 세션은 자신의 설정 폴더(홈)를 통해 그 조합을 읽습니다.

예를 들어 기본 Claude Code 세션에서 `paper-driller`를 읽을 때는 다음 경로를 따라갑니다. 화살표는 링크가 가리키는 방향입니다.

```text
~/.claude/skills
  → ~/.agent-skills/modes/day/claude/skills
      └── paper-driller → 저장소의 sources/skills/paper-driller
```

저장소에는 원본과 설치 규칙이 있습니다.

```text
agent-skills/
├── install.py                     # 설치·제거·점검 명령
├── install.sh, install.ps1, setup # install.py를 실행하는 진입점
├── catalog.json                   # 패키지, 원본 경로, 외부 커밋, 프리셋
├── submodes.json                  # 세부 모드의 조합
├── sources/
│   ├── skills/                    # 각 스킬의 SKILL.md와 부속 파일
│   ├── agents/                    # Claude용 .md와 Codex용 .toml
│   └── hooks/                     # 특정 작업 뒤에 실행할 스크립트
├── skillmap/                      # 의존성 분석, 그래프, 세부 모드
│   └── docs/                      # 점검 규칙과 판정 지침
├── automation/                    # aha의 macOS 예약 실행 설정 (현재 등록하지 않음)
└── tests/                         # python3 -m unittest discover -s tests
```

사용자 홈에는 설치하거나 명령을 실행할 때 필요한 경로가 생깁니다. `~`는 사용자 홈을 뜻합니다.

```text
~/.agent-skills/
├── repo/                  # 한 줄 설치 명령으로 받은 저장소
├── vendor/                # 외부 저장소에서 받은 버전별 원본
├── overlays/              # 설치 경로나 호출 설정을 조정한 외부 스킬 등
├── modes/
│   ├── day/               # claude/와 codex/ 아래에 각각 낮 조합
│   └── night/             # claude/와 codex/ 아래에 각각 밤 조합
├── homes/night/           # 밤 세션이 쓸 하네스별 홈
├── state.json             # 설치기가 관리하는 항목의 기록
├── backups/               # 설치 전에 있던 파일의 백업
└── graph.html             # 설치된 항목 사이의 의존성 그래프
```

Claude Code의 모드 폴더에는 `skills/`, `agents/`, `commands/`가 있습니다. Codex에서는 `commands/` 자리에 `prompts/`가 있습니다. Hermes는 모드를 나누지 않고 `~/.hermes/skills/`에 스킬을 설치합니다.

## 설치

Python 3.9 이상과 git을 준비한 뒤, 운영체제에 맞는 명령 한 줄을 실행하세요. 설치기는 Python 표준 라이브러리를 씁니다. 플러그인(plugin)은 하네스에 기능을 추가하는 확장입니다. 아래 카탈로그의 플러그인을 설치하려면 터미널에서 `claude` 명령도 실행할 수 있어야 합니다.

**macOS 또는 Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/irregular6612/agent-skills/master/install.sh | bash
```

**Windows PowerShell** (Windows에서의 동작은 아직 검증 전입니다.)

```powershell
irm https://raw.githubusercontent.com/irregular6612/agent-skills/master/install.ps1 | iex
```

명령을 실행하면 저장소를 기본 경로인 `~/.agent-skills/repo`에 받고 선택 화면을 엽니다. 이미 저장소를 받았다면 그 폴더에서 `python3 install.py`로 같은 화면을 여세요.

1. 처음 스킬 하나만 써 보려면 `korean-scholarship-search`를 입력하세요. 번호나 범위(`1 3 5-8`), 패키지 안의 스킬(`k-dense:literature-review`), 프리셋 이름(`mine`, `day`, `night`)도 입력할 수 있습니다.
2. 화면에 표시된 모드와 하네스를 확인한 뒤 설치를 진행하세요. 기본 모드는 `day`입니다. 선택 화면에서 입력한 프리셋 이름은 설치할 목록을 고릅니다.
3. 설치한 하네스에서 새 세션을 여세요. 위 스킬을 골랐다면 “장학금 검색 및 조회”라고 요청해 사용할 수 있습니다.

## 자주 쓰는 명령

아래 명령은 `install.py`가 있는 저장소 폴더에서 실행합니다. 한 줄 설치 명령을 썼다면 macOS와 Linux에서는 `cd ~/.agent-skills/repo`로 이동하세요.

```bash
python3 install.py list                                # 전체 목록. [x]는 설치된 패키지
python3 install.py list --installed --mode night       # 밤 모드에 설치된 패키지
python3 install.py install ditto-writer autoresearch   # 두 패키지 추가
python3 install.py install k-dense:literature-review   # 묶음에서 한 스킬만 추가
python3 install.py uninstall autoresearch              # 설치 기록에 있는 패키지 제거
python3 install.py sync --mode night                   # 밤 프리셋과 비교해 추가·제거
python3 install.py check --mode night                  # 밤 모드의 의존성 점검
python3 install.py doctor --mode night                 # 고칠 수 있는 문제와 수동 점검 항목 확인
python3 install.py graph --open                        # 의존성 그래프를 브라우저로 열기
python3 install.py skillmap modes                      # 세부 모드 목록 보기
python3 install.py skillmap run paper -- claude        # 논문 작업용 Claude Code 세션 열기
```

`uninstall`은 패키지 이름을 생략하면 제거할 항목을 물어봅니다. `uninstall --all`은 선택한 모드의 설치 기록 전체를 대상으로 하며, 공유 항목도 제거될 수 있습니다. `doctor`가 제안한 자동 수리를 적용하려면 `--fix`를 붙이세요.

| 옵션 | 쓰임 |
|---|---|
| `--harness claude,codex,hermes` | 설치할 하네스를 쉼표로 구분합니다. 기본값은 홈 폴더나 실행 명령이 발견된 하네스입니다. |
| `--mode day`, `--mode night` | 설치·제거·점검할 모드를 고릅니다. 기본값은 `day`이고, `install --preset night`의 기본 대상은 `night`입니다. |
| `--method link`, `--method copy` | 스킬 파일을 링크하거나 복사합니다. 기본값은 macOS·Linux에서 `link`, Windows에서 `copy`입니다. |
| `--dry-run` | 설치·제거·동기화로 바뀔 항목을 미리 봅니다. |
| `-y`, `--yes` | 확인 질문을 생략합니다. |

## 낮과 밤 조합 선택하기

`mine`, `day`, `night`는 설치할 패키지 목록이고, 세션을 열 때 선택할 수 있는 모드는 `day`와 `night`입니다. 프리셋에 들어 있는 패키지 중 선택한 하네스를 지원하는 항목이 설치됩니다.

- **`mine` (22개)** — 아래 ‘내 스킬’ 표에서 Claude Code와 Codex를 지원하는 20개에 `dev-agents`, `research-agents`를 더합니다. Hermes 전용인 `lab-claude`와 `blog-publish`는 개별 설치할 수 있습니다. `fable-review`는 `herdr-spawn`이 있어야 해서 `day`와 `night`에만 들어갑니다.
- **`day` (46개)** — `mine`에 `juhyeon-hooks`, `fable-review`와 아래 외부 플러그인 6개를 더합니다. 외부 패키지로 `mattpocock-skills`, `taste-skill`, `impeccable`, `k-dense`, `cloudflare-skills`, `document-skills`, `notebooklm`, `eli5`, `karpathy-guidelines`, `claude-official-skills`, `agent-browser`, `kordoc`, `find-skills`, `vercel-react-best-practices`, `herdr`, `herdr-spawn`이 들어갑니다.
- **`night` (31개)** — `mine`에 `fable-review`, `pstack`, `document-skills`, `notebooklm`, `agent-browser`, `kordoc`, `vercel-react-best-practices`, `herdr`, `herdr-spawn`을 더합니다.

두 모드를 처음 준비할 때는 각 프리셋을 한 번씩 설치하세요. 나중에 `catalog.json`의 프리셋을 고쳤다면 `python3 install.py sync --mode day` 또는 `python3 install.py sync --mode night`로 해당 모드를 맞추세요.

```bash
python3 install.py install --preset day
python3 install.py install --preset night
```

모드 전환은 새 세션의 홈을 고르는 일입니다. 낮에는 평소처럼 `claude` 또는 `codex`를 실행하세요. 밤에는 macOS·Linux의 다른 터미널에서 저장소 폴더로 이동한 뒤, 사용할 도구에 맞는 한 줄을 실행하세요. `home` 명령이 밤 세션용 홈을 준비하고 그 경로를 돌려줍니다.

```bash
CLAUDE_CONFIG_DIR="$(python3 install.py home night claude)" claude
CODEX_HOME="$(python3 install.py home night codex)" codex
```

두 터미널을 열어 두면 낮과 밤 세션을 동시에 쓸 수 있습니다. 두 모드는 기본 홈의 대화 기록, 로그인 정보, 설정을 함께 씁니다. Codex의 밤 세션은 기본 설정에 밤 서브에이전트 목록을 반영한 `config.toml`을 읽습니다. 플러그인, 외부 도구를 연결하는 MCP 서버, 훅(특정 시점에 실행하는 스크립트), 전역 지침도 모드 간에 공유합니다. 공유 항목만 있는 패키지는 `sync`의 제거 대상에서 빠집니다.

한 작업에 집중할 때는 `paper`(논문), `autopilot-code`(개발), `cloud`(Cloudflare), `design`(디자인), `office`(문서) 중에서 세부 모드를 고르세요. `python3 install.py skillmap run paper+office -- claude`처럼 두 세트를 합칠 수도 있습니다.

## 패키지 목록

아래 표의 패키지 이름을 설치 명령이나 선택 화면에 입력하세요.

### 내 스킬

논문 읽기와 글쓰기부터 장학금 검색까지, 각 스킬이 맡는 작업과 지원 하네스는 다음과 같습니다.

| 패키지 | 대상 | 하는 일 |
|---|---|---|
| `ditto-writer` | claude + codex | 내 글에서 뽑은 문체로 글을 다시 쓴다. 고칠 때마다 새로운 평가자가 이전 평가를 보지 않고 읽는다. |
| `iterative-academic-writer` | claude + codex | 논문 섹션, 제안서, 학업계획서(SoP)를 반복해서 고친다. 글쓰기 원칙과 사실관계를 점검하며, 서브에이전트 `academic-reviewer`를 포함한다. |
| `paper-readability-review` | claude + codex | 두 에이전트가 논문 PDF를 따로 읽고 가독성 10개 기준의 평가와 학회·저널 심사 의견을 여백에 담은 PDF를 만든다. 블라인드 심사에서는 이력 없는 `claude -p` 세션에 PDF만 주고, 저자 답변 뒤에 다시 판정한다. |
| `paper-radar` | claude + codex | 관심 주제별로 새 논문을 모은다. 중복을 거르고 학습 가치가 높은 순서로 정리한다. |
| `paper-driller` | claude + codex | 논문 1편으로 5,000자 이내의 동반 노트(general-v2)를 핵심 도표와 함께 만든다. |
| `paper-understand` | claude + codex | 문답을 통해 논문 한 편을 읽는다. 학습 상태를 저장해 다음 세션에서 이어 간다. |
| `paper-banana` | claude + codex | 논문 본문으로 연구 방법 그림, 통계 그래프, 구조도를 만들고 평가한다. PaperBanana v0.3.0을 포함한다. Gemini·OpenAI API 또는 Claude·ChatGPT 요금제(`claude_code`, `codex`, `codex_imagen`)를 쓸 수 있고, 에이전트별로 제공자를 고를 수 있다. |
| `research-deck` | claude + codex | 여러 논문을 연구 질문별로 엮어 발표 자료(.pptx)와 슬라이드별 대본을 만든다. |
| `latex-publication` | claude + codex | 한글 LaTeX 설정, Markdown 본문의 TeX 삽입, PDF 빌드, 섹션 분리, Overleaf 전송을 지원한다. 서브에이전트 3개를 포함한다. |
| `research-proposal` | claude + codex | 연구 아이디어를 선행 연구·가설·실험 설계·일정이 있는 연구 계획서로 발전시킨다. |
| `weekly-report-writer` | claude + codex | 프로젝트의 git 변경을 분석해 학술 형식 주간 연구 보고서를 쓴다. |
| `autoresearch` | claude + codex | 변수 하나를 바꾸고 결과를 측정한다. 측정값에 따라 변경을 유지하거나 되돌리는 실험을 반복한다. |
| `aha` | claude + codex | 깨달은 것 하나를 gbrain의 개념 페이지(`concepts/`)에 맥락·원래 이해와 함께 기록한다. 블로그 글은 요청할 때만 쓴다. |
| `book-note` | claude + codex | 책 1권의 Obsidian 책 노트를 만든다. 사람이 읽고 고친 뒤 Verified로 검수한다. |
| `concept-note` | claude + codex | 개념 1개의 Obsidian 개념 노트를 쓰거나 고친다. frontmatter를 여섯 키로 통일하고 검사 스크립트로 확인한다. |
| `fable-review` | claude + codex | Fable에게 글·코드 리뷰를 맡기고, 리뷰어를 지금 Herdr 탭의 옆 pane에 띄워 보이게 한다. `herdr-spawn`의 실행 스크립트를 쓴다. |
| `media-note` | claude + codex | 영상·팟캐스트 1편으로 700단어 이내의 요약 노트(media-v1)를 만든다. 시각 링크가 달린 목차 표와 중심 키워드를 담는다. 자막이 없으면 음성을 받아쓴다(Apple Silicon). `uv` 필요. |
| `vault-wiki` | claude + codex + hermes | Obsidian 노트 보관함을 바탕으로 질문에 답하고 결과를 위키에 반영한다. |
| `korean-scholarship-search` | claude + codex | 한국장학재단·대학·재단·기업의 장학금 공고를 찾는다. |
| `gist-library-room-booking` | claude + codex | GIST 중앙도서관 스터디룸·강의실 빈 방을 찾고 예약한다. |
| `aside-browser` | claude + codex | 로그인된 개인 계정 작업을 Aside CLI로 처리한다 (`aside` CLI 필요). |
| `lab-claude` | hermes | 공부·연구 작업을 연구실 Claude Code에 맡기고 결과를 받아 온다. 별도 대화 화면을 열지 않는다. |
| `blog-publish` | hermes | `publish: ready` 논문 노트와 그림만 커밋 하나로 블로그에 올린다. |

### 내 서브에이전트와 훅

개발·보고서 작업을 맡길 서브에이전트와 논문 노트를 검사하는 훅을 설치할 수 있습니다.

| 패키지 | 대상 | 포함 |
|---|---|---|
| `dev-agents` | claude + codex | code-reviewer, debugger, security-reviewer, test-writer (`autopilot-code` 세부 모드가 씀) |
| `research-agents` | claude + codex | report-planner, report-reviewer (`weekly-report-writer`가 부름) |
| `juhyeon-hooks` | claude + codex | hook 스크립트를 링크하고 `~/.claude/settings.json`에 PostToolUse 논문 노트 검사기를 등록한다. |

### 외부 스킬

설치기는 각 원작자의 저장소에서 표에 적힌 커밋의 파일을 받습니다. 커밋 열은 전체 식별자의 앞 일곱 자리입니다.

| 패키지 | 원작자 저장소 | 커밋 | 라이선스 | 포함 항목 |
|---|---|---|---|---|
| `taste-skill` | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | `952435f` | MIT | design-taste-frontend (tasteskill 2.5에서 원작자가 11개 스킬을 하나로 합침). impeccable과 같은 요청을 두고 겹치지 않도록 이름으로 부를 때만 실행됨(`/design-taste-frontend`) |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `179c391` (skill-v4.13.2) | Apache-2.0 | impeccable (`/impeccable shape·critique·audit·polish·bolder…` 등 하위 명령으로 웹·앱 화면 설계·점검·다듬기). 처음 실행할 때 원작자 GitHub releases에서 엔진 실행 파일을 `~/.impeccable`에 받음. 편집 때마다 도는 검사 hook은 설치하지 않으며 프로젝트마다 `/impeccable hooks on`으로 켬 |
| `k-dense` | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | `4c84072` | MIT | autoskill, citation-management, latex-posters, literature-review, markdown-mermaid-writing, pptx-posters, research-grants, scientific-schematics, scientific-slides |
| `pstack` | [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack) | `a19705b` | MIT | `pstack/skills/` 전부 + subagent `poteto-agent`, `comment-sicko`. `night` 프리셋에 포함 |
| `mattpocock-skills` | [mattpocock/skills](https://github.com/mattpocock/skills) | `f72828b` | MIT | `skills/engineering/` 전부 + grill-me, grilling, handoff, teach, to-questionnaire, wait-what, writing-for-agents. `day` 프리셋에 포함 |
| `superpowers` | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1` | MIT | `skills/` 전부 |
| `cloudflare-skills` | [cloudflare/skills](https://github.com/cloudflare/skills) | `47dfc2c` | Apache-2.0 | `skills/` 전부 |
| `document-skills` | [anthropics/skills](https://github.com/anthropics/skills) | `c82f95b` | Anthropic 독점 라이선스 (원본 `LICENSE.txt`) | docx, pdf, pptx, xlsx |
| `claude-official-skills` | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | `0222014` | Apache-2.0 | frontend-design, skill-creator, claude-automation-recommender |
| `notebooklm` | [teng-lin/notebooklm-py](https://github.com/teng-lin/notebooklm-py) | `b24444b` | MIT | notebooklm |
| `eli5` | [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5) | `a766623` | MIT | eli5 |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) | `71e158f` | MIT | find-skills |
| `vercel-react-best-practices` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices) | `5a37a63` | MIT (README·SKILL.md에 표기, LICENSE 파일 없음) | vercel-react-best-practices (React·Next.js 성능 규칙 70개) |
| `agent-browser` | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | `0d418bb` | Apache-2.0 | agent-browser (`npm install -g agent-browser && agent-browser install` 필요) |
| `kordoc` | [chrisryugj/kordoc](https://github.com/chrisryugj/kordoc) | `289ceea` | MIT | kordoc (.hwp/.hwpx 읽기·쓰기, Node.js 20+ 필요) |
| `herdr` | [herdrdev/herdr](https://github.com/herdrdev/herdr) | `2ecf19a` (v0.9.5) | Apache-2.0 | herdr (Herdr pane·탭·에이전트 제어, herdr CLI 필요) |
| `herdr-spawn` | [mateo-di/herdr-spawn](https://github.com/mateo-di/herdr-spawn) | `958f25d` | MIT | herdr-spawn (Claude Code·Codex를 옆 Herdr pane이나 lane 탭에 띄우고 조율). 원작자의 Claude 플러그인 hook(Stop 유지, `/coordinator`)은 설치하지 않음. herdr 0.9.1+와 jq 필요 |
| `rea` | [morluto/rea](https://github.com/morluto/rea) | `144843c` | MIT | reverse-engineer-anything + `rea` MCP 서버 (`npm install --global rea-agents` 필요) |
| `karpathy-guidelines` | [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) | `2c60614` | 원본에 명시되지 않음 | CLAUDE.md → 전역 지침 |

외부 스킬과 플러그인의 저작권과 라이선스는 각 원작자에게 있습니다. `document-skills`도 설치하는 기기에서 Anthropic 저장소로부터 직접 받습니다.

설치기는 받은 원본을 보존합니다. `pstack`처럼 스킬 폴더 밖의 문서를 가리키는 경우, 해당 링크를 절대 경로로 바꾼 사본을 `~/.agent-skills/overlays/rebased/`에 만듭니다. 이름으로 호출할 때만 실행할 Codex 스킬은 사본의 `agents/openai.yaml`에 `allow_implicit_invocation: false`를 설정합니다. 이 사본의 `SKILL.md`는 링크가 아닌 실제 파일로 복사합니다. Codex는 `SKILL.md`가 symlink인 스킬을 경고 없이 건너뛰기 때문입니다.

### 외부 플러그인

아래 패키지는 MCP 서버, 훅, 전용 실행 기능을 쓰므로 `claude` 명령으로 설치합니다. 마지막 열은 플러그인을 제공하는 저장소(marketplace)입니다.

| 패키지 | 하는 일 | marketplace |
|---|---|---|
| `understand-anything` | 코드베이스 지식 그래프와 대시보드 | [Lum1104/Understand-Anything](https://github.com/Lum1104/Understand-Anything) |
| `context7` | 최신 라이브러리 문서 MCP | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `code-review` | PR 리뷰 `/code-review` 명령 | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `ralph-loop` | Ralph loop 명령 + Stop hook | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `learning-output-style` | Learning 출력 스타일 (SessionStart hook) | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| `cloudflare-mcp` | Cloudflare API·문서·바인딩 MCP 서버 | [cloudflare/skills](https://github.com/cloudflare/skills) |

## 출처와 수정 내역

다른 저장소에서 가져온 내 skill·subagent입니다. 버전은 가져올 때 기준이 된 upstream 커밋(또는 태그)입니다. 표에 없는 것은 직접 만든 것입니다.

| 패키지 | 출처 (버전) | 라이선스 | 우리가 바꾼 것 |
|---|---|---|---|
| `paper-banana` | 엔진: [llmsresearch/paperbanana](https://github.com/llmsresearch/paperbanana) `v0.3.0` (2026-06-12). SKILL.md는 [iamseungpil/claude-for-dslab](https://github.com/iamseungpil/claude-for-dslab) `skills/paper-banana` (`caaf816`, 2026-04-23)와 일부 겹침 | 엔진 MIT | 에이전트 슬롯별 모델 지정과 Gemini 등급표, 슬롯 값 `provider:model`로 provider 섞기, `codex`·`codex_imagen` provider 추가, `claude_code` provider를 사용자 설정·MCP 없이 격리, 이미지 기본값 `gemini-3-pro-image`, `show-config`에 슬롯별 provider 표시. 엔진은 런타임 파일만 snapshot (갱신 절차는 표 아래) |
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
- 직접 만든 것: aha, blog-publish, book-note, concept-note, ditto-writer, gist-library-room-booking, lab-claude, media-note, paper-driller, paper-radar, paper-understand, research-deck, research-proposal, vault-wiki, latex-publication의 subagent 3개. 각 skill 파일과 위 upstream들, 설치된 외부 저장소 16개를 비교해 겹치는 내용을 찾지 못한 것을 근거로 했습니다.

## 내 스킬 추가하기

새 스킬은 원본 폴더를 만들고 `catalog.json`의 `packages` 배열에 등록하면 이름으로 설치할 수 있습니다.

1. `sources/skills/<name>/SKILL.md`에 스킬의 이름(`name`), 설명(`description`), 작업 지침을 씁니다. 기존 스킬의 `SKILL.md`처럼 파일 맨 위의 `---` 두 줄 사이에 이름과 설명을 넣습니다.
2. 아래는 기존 `aha` 항목의 구조입니다. 새 항목에는 고유한 `id`, 제목, 설명을 쓰세요. 각 `items` 항목에서 `harness`는 설치 대상, `src`는 저장소 안의 원본, `dest`는 하네스가 읽을 경로입니다.

```json
{
  "id": "aha",
  "group": "mine",
  "title": "aha",
  "description": "깨달은 것 하나를 second brain(gbrain)의 개념 페이지에 맥락·원래 이해와 함께 기록한다. 블로그 글은 요청할 때만 쓴다.",
  "items": [
    {"harness": "claude", "dest": "skills/aha", "src": "sources/skills/aha"},
    {"harness": "codex", "dest": "skills/aha", "src": "sources/skills/aha"}
  ]
}
```

3. 저장소 폴더에서 `python3 install.py list`로 새 항목을 확인하세요. `python3 install.py install <name>`의 `<name>` 자리에 등록한 `id`를 넣어 설치하세요.
