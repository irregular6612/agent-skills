---
name: paper-readability-review
description: 논문 PDF를 맥락을 공유하지 않는 독립 에이전트 둘이 따로 평가하고, 결과를 리뷰 PDF 하나로 묶는다. (A) 가독성 에이전트는 10개 기준(논리·두괄식·비전문가 접근성·단어 선택·AI 문체·압축도·연결성·절 내부 흐름·질문 회수·기여–결과 대응)을 기준별 100점으로 채점하고, 본문 위에 하이라이트 + 수정 샘플 카드를 붙인다. (B) 품질 에이전트는 지정한 학회·저널(기본 ICML; 내장 ICML·NeurIPS·ICLR·CogSci, 그 밖의 학회·저널도 요청 시 그 심사 기준을 찾아 적용) 리뷰어 입장에서 핵심 약점 기준 구성 평가·핵심 claim 3개와 필요한 evidence·soundness 반례 질문·결정권자(AC·편집자) 관점 치명적 약점 우선순위·표현 지적 vs 구조적 약점을 낸다. 사용자가 자기 논문이나 학생·동료 원고를 첨부하고 "가독성 봐줘", "리뷰 PDF 만들어줘", "피드백 달아줘", "ICML 리뷰어처럼 봐줘", "NeurIPS 기준으로 봐줘", "Scientific Data 리뷰어처럼", "점수 매겨줘" 같은 요청을 할 때 사용한다. 블라인드 모드는 저장소·대화·설정과 끊긴 새 `claude -p` 세션에 PDF만 주고 심사(1부)와 글 평가 열 영역(2부)을 마크다운으로 받고, 원하면 저자 응답(rebuttal)을 한 번 더 판정받는다. MANDATORY TRIGGERS - 가독성 리뷰, 논문 피드백, readability review, 박스 코멘트, 마진 코멘트, annotated review, paper feedback, 리뷰 PDF, 원고 점검, 논문 점수, ICML 리뷰, NeurIPS 리뷰, ICLR 리뷰, CogSci 리뷰, 저널 리뷰, 리뷰어 관점, reject 근거, soundness 점검, claim-evidence, blind 리뷰, 블라인드 리뷰 받아줘, Fable한테 blind, 이 pdf로 리뷰 다시, blind-paper-review
---

# Paper Review: 가독성 + 학회·저널 품질 리뷰

모드는 둘이다. 사용자가 "blind", "블라인드"라고 하면 블라인드 모드(아래 "블라인드 모드" 절)로, 아니면 기본 모드(리뷰 PDF)로 간다.

- **기본 모드**: 세션 안에서 두 에이전트가 따로 평가하고 하이라이트·마진 카드가 붙은 리뷰 PDF를 만든다.
- **블라인드 모드**: 이력 없는 별도 CLI 세션이 PDF만 보고 리뷰를 마크다운으로 쓴다. 세션의 CLAUDE.md·메모리·스킬까지 끊어야 할 때 쓴다.

원고 PDF 하나를 **서로 맥락을 공유하지 않는 두 에이전트**가 따로 평가한다. 원고가 `.docx`면 먼저 PDF로 바꾼다(LibreOffice: `soffice --headless --convert-to pdf`). 오케스트레이터(너)는 평가하지 않는다. 두 에이전트를 띄우고, 결과 JSON을 검증하고, PDF로 묶는 일만 한다.

```
[원고 PDF]
    ├─▶ 에이전트 A: 가독성   (agents/readability.md) ─▶ readability.json
    └─▶ 에이전트 B: VENUE 리뷰 (agents/quality.md)    ─▶ quality.json
                                  ↓ (두 JSON은 빌드 스크립트에서만 만난다)
              build_review_pdf.py ─▶ PAPER_review.pdf
```

## 결과 PDF 구성

1. **표지**: A 총점과 한 줄 진단, B 한 줄 판정과 결정권자 우선순위 상위 3, 목차, 카드 범례
2. **A-1 점수표**: 10개 기준 점수(각 100점)와 핵심 한 줄, 기준별 근거와 가장 효과 큰 수정, 질문 회수표
3. **A-2 원문 + 마진 카드**: 하이라이트된 구절마다 [두괄식 진단 + 그대로 붙여 넣을 수정 샘플]
4. **A-3 수정 로드맵**: 카드를 우선순위순으로 정렬
5. **B VENUE 리뷰**: 적용한 심사 기준 · 구성 평가 · claim 3개 ↔ evidence · 반례 질문 · 결정권자 우선순위 · 구조적 약점 vs 표현 지적

## Workflow

### 0. VENUE 정하기

사용자 요청에서 투고처를 읽는다.

- 이름을 말했으면 그대로 쓴다. 예: "NeurIPS 기준으로", "Scientific Data에 낼 원고"
- 원고나 파일 경로에 투고처가 드러나 있어도(예: `25-ScientificData/`) **사용자가 말하지 않았으면 추측하지 않는다.** 기본값 `ICML`로 돌리고, 보고할 때 "경로상 X 투고로 보이는데, X 기준으로 다시 돌릴까요?"라고 한 줄 묻는다.
- 내장 프로필: ICML · NeurIPS · ICLR · CogSci. 그 밖의 학회·저널은 에이전트 B가 공식 리뷰어 가이드를 찾아 기준을 세운다(`agents/quality.md` 0절).

### 1. 작업 폴더 준비

원고 옆이나 scratchpad에 작업 폴더를 만든다. 이후 경로는 모두 절대경로로 쓴다.

```
WORK/
  readability.json   ← 에이전트 A가 씀
  quality.json       ← 에이전트 B가 씀
  PAPER_review.pdf   ← 빌드 결과
```

### 2. 두 에이전트를 동시에 띄운다 (격리 규칙)

**한 메시지에서 Agent 도구를 두 번** 호출해 병렬로 띄운다. 둘 다 `subagent_type: "general-purpose"`이다. **fork를 쓰지 않는다.** fork는 오케스트레이터의 맥락을 물려받아 격리가 깨진다.

프롬프트에는 아래 세 줄만 넣는다. 오케스트레이터가 논문에서 받은 인상, 사용자와 나눈 대화, 다른 에이전트의 존재는 넣지 않는다.

```
<SKILL_DIR>/agents/readability.md 를 읽고 그 지시를 그대로 따르라.
PAPER=<원고 PDF 절대경로>
OUT=<WORK>/readability.json
```

```
<SKILL_DIR>/agents/quality.md 를 읽고 그 지시를 그대로 따르라.
PAPER=<원고 PDF 절대경로>
OUT=<WORK>/quality.json
VENUE=<0단계에서 정한 학회·저널>
```

VENUE는 에이전트 B에만 준다. 가독성 평가는 투고처와 무관하다.

`<SKILL_DIR>`은 이 SKILL.md가 있는 폴더다. 사용자가 특정 독자층·분야를 지정했으면 해당 에이전트 프롬프트에 한 줄만 덧붙인다. 예: "독자: 인지과학 전공 비ML 연구자".

### 3. 빌드

두 에이전트가 모두 끝나면 빌드한다.

```bash
python3 <SKILL_DIR>/build_review_pdf.py \
  --input PAPER.pdf \
  --readability WORK/readability.json \
  --quality WORK/quality.json \
  --output WORK/PAPER_review.pdf
```

여러 학회·저널 기준으로 보고 싶다면(예: ICML로 돌린 뒤 Scientific Data로 한 번 더), VENUE마다 에이전트 B를 따로 띄워 `quality_<venue>.json`을 만든다. 기존 JSON은 지우지 않는다. 그다음 `--quality`에 JSON을 모두 넘기면 한 PDF 안에 B-1, B-2, …로 들어간다. 가독성 결과는 다시 만들지 않는다.

**집중 분석 (선택, C절):** 사용자가 특정 분석 하나를 깊이 봐 달라고 하면 그 주제만 보는 에이전트를 따로 띄운다(예: "identity consistency 계산에 문제 없는지"). 이 에이전트도 fresh agent이고, 앞선 리뷰의 결론을 프롬프트에 넣지 않는다. 대신 원고, 관련 코드·결과 폴더 경로, 아래 스키마를 준다. 결과는 `--extra extra_<topic>.json ...`으로 넘기고, PDF 끝에 C(여러 개면 C-1, C-2, …)로 들어간다.

```json
{"schema": "paper-review-extra-v1", "title": "...", "scope": "본 범위·파일", "summary": "두괄식 결론",
 "findings": [{"rank": 1, "severity": "fatal|major|minor", "issue": "...", "where": "...",
               "detail": "...", "check": "확인 방법", "fix": "처방"}]}
```

스크립트는 다음을 검증한다: 점수 id 1–10이 모두 있는지, 점수가 0–100인지, 카드의 `criterion`이 유효한지, claim이 3개인지. 총점(10개 기준 평균)은 스크립트가 계산한다.

### 4. phrase 불일치 처리

`[WARN] phrase not found`가 나오면 해당 카드는 PDF에 빠진다. 경고 목록을 **에이전트 A에게만** SendMessage로 돌려보내 그 카드의 `phrase`만 고치게 한다. 오케스트레이터가 직접 phrase를 고치지 않는다. 수정 후 다시 빌드한다. 경고가 3건 이하이고 두 번 돌려도 남으면 그대로 두고 사용자에게 보고한다.

### 5. critic-loop (레이아웃 점검)

```bash
python3 -c "
import fitz, os, sys
os.makedirs(sys.argv[2], exist_ok=True)
for i, p in enumerate(fitz.open(sys.argv[1])):
    p.get_pixmap(dpi=110).save(f'{sys.argv[2]}/p{i:02d}.png')
" WORK/PAPER_review.pdf WORK/critic
```

PNG를 보며 확인한다.

- [ ] 카드가 잘리지 않고 8pt 근처 크기로 읽히는가
- [ ] 하이라이트가 정확한 구절 위에 있는가
- [ ] 페이지당 카드 5개 이하인가. 넘으면 에이전트 A에게 normal 카드를 줄이게 한다
- [ ] 표지·점수표·VENUE 리뷰 페이지에 겹침이나 빈 칸이 없는가

**내용은 고치지 않는다.** critic-loop은 레이아웃만 본다. 점수나 판정이 이상해 보여도 오케스트레이터가 바꾸지 않는다. 두 평가의 독립성이 이 스킬의 핵심이다.

### 6. 보고

사용자에게 다음을 짧게 알린다.

- PDF 절대경로
- A 총점과 가장 낮은 기준 2개
- B의 VENUE, 한 줄 판정, fatal 개수
- 남은 경고가 있으면 그 내용

## 블라인드 모드

원고를 처음 보는 모델 하나에게 PDF만 주고 리뷰를 받는다. 리뷰어는 저장소, 대화 이력, 부록, 이전 리뷰를 보지 못한다.
너(본 세션)는 준비와 실행, 결과 전달만 한다. 리뷰를 대신 쓰거나 리뷰어에게 원고에 대한 설명을 덧붙이지 않는다.

### 입력

- 리뷰할 PDF. 사용자가 따로 말하지 않으면 **부록이 없는 PDF**를 쓴다(빌드가 `_no_appendix.pdf`를 만들면 그것).
  PDF가 최신 원고로 빌드된 것인지 먼저 확인하고, 아니면 빌드한 뒤 진행한다.
- 프롬프트는 `<SKILL_DIR>/blind/prompt.md`를 그대로 쓴다. 첫 문단의 원고 종류(언어, 부록 유무, 벤치마크 논문)와 1부의 심사 기준이
  원고와 다르면 실행용 사본에서만 그 부분을 바꾼다. 사용자가 이번에만 물을 것을 더하면(예: 분량, 특정 절) `prompt.md`는 고치지 않고
  실행용 사본의 "# 형식" 절 앞에 별도 절로 붙인다. 원고의 내용이나 저자의 의도를 프롬프트에 적지 않는다.

### 실행

1. 세션 스크래치패드에 새 폴더(`$B`)를 만든다. 그 안에 `room/`을 만들고 PDF를 `room/document.pdf`로 복사한다.
   `room/`에는 이 파일 하나만 둔다. 프롬프트 사본은 `$B/prompt.md`로 `room/` 밖에 둔다.
2. `room/`에서 아래 명령을 돌린다. 저장소 밖이고 사용자 설정을 읽지 않으므로 CLAUDE.md, 메모리, 스킬의 영향이 없다.

```bash
cd "$B/room" && env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT \
  claude -p --model claude-fable-5-2 --setting-sources project --strict-mcp-config \
  --disable-slash-commands --tools Read --allowedTools Read --output-format text \
  < "$B/prompt.md" > "$B/review.md" 2> "$B/err.log"
```

   - 샌드박스 밖에서 돌린다(중첩된 CLI가 로그인 정보를 읽어야 한다). 타임아웃은 10분으로 둔다.
   - 모델은 사용자가 따로 말하지 않으면 `claude-fable-5-2`다.
   - 끝나면 종료 코드와 `review.md`의 크기를 확인한다. 비어 있으면 `err.log`를 보고 원인을 고친 뒤 다시 돌린다.
3. `review.md`를 원고의 리뷰 기록 폴더에 저장한다. 파일 이름에 회차와 무엇을 본 판인지를 적는다
   (예: `blind_r12_pdf_<판 설명>_fable.md`). 이번에 쓴 프롬프트가 `prompt.md`와 다르면 그것도 함께 저장한다.

### 2단계: 방어를 주고 다시 판단받기

원고가 있는 프로젝트에 리뷰 방어 기록이 있으면(예: `paper/review/review_defense.md`) 첫 리뷰 뒤에 한 번 더 돌린다.
첫 리뷰는 방어 없이 받는다. 방어를 먼저 주면 리뷰어가 무엇을 스스로 찾아냈는지 알 수 없다.

1. 방어 기록에서 각 항목의 **"지적"과 "리뷰어에게 주는 응답"만** 떼어 `room/author_response.md`로 만든다. "입장", "남는 것", 저장소 경로, 내부 번호 설명은 빼고, 항목 번호만 남긴다.
2. 첫 리뷰 전문을 `room/first_review.md`로 둔다. `room/`에는 `document.pdf`, `first_review.md`, `author_response.md` 세 파일만 있다.
3. 같은 명령으로 돌리되 프롬프트는 아래를 쓴다. 출력은 `review_round2.md`로 받는다.

```
이 폴더의 document.pdf는 논문 원고이고, first_review.md는 이 원고에 대한 첫 심사, author_response.md는 그 심사의 일부 지적에 대한 저자의 응답이다.
세 파일을 모두 읽어라. 첫 심사를 쓴 심사자의 입장에서 저자의 응답을 평가해 달라.

응답 항목마다 다음을 쓴다.
- 판정: 받아들임 / 일부 받아들임 / 받아들이지 않음.
- 이유 두세 문장. 응답이 원고에 실제로 적힌 내용과 맞는지 확인하고, 원고에 없는 내용에 기댄 응답은 그렇게 밝힌다.
- 일부 받아들임이나 받아들이지 않음이면, 남은 문제가 글로 풀리는지 새 실험이 있어야 하는지와 최소한 무엇이 필요한지.

마지막에 다음을 쓴다.
- 응답을 반영한 뒤의 권고와 확신도. 첫 심사의 권고에서 바뀌었는지와 그 이유.
- 응답 뒤에도 남는 치명적인 약점의 순서.
- 저자의 응답 가운데 원고 본문에 옮겨 적어야 하는 문장(응답에는 있는데 원고에는 없는 것).

저자의 응답이라고 해서 받아 줄 필요는 없다. 논리가 서지 않으면 그렇게 판정한다. 한국어로 쓴다.
```

4. 둘째 판정을 리뷰 기록 폴더에 `blind_r<회차>b_rebuttal_<모델>.md`로 저장하고, 프로젝트의 리뷰 장부에 판정을 반영한다(받아들여진 방어, 본문에 옮겨야 한다고 한 문장, 여전히 남는 약점).

### 결과 전달

리뷰 전문을 읽고 사용자에게 다음을 전한다. 결론을 먼저 쓴다.

- 1부: 권고, 치명 약점의 순위, 이전 회차가 있으면 달라진 점. 수락 조건 가운데 새 실험이 필요한 것과 글로 풀 수 있는 것.
- 2부: 열 영역의 점수 표, 점수가 낮은 영역의 걸린 곳과 수정 샘플 가운데 그대로 쓸 만한 것.
- 마무리의 다섯 가지 우선순위.
- 2단계를 돌렸으면: 항목별 판정 표, 권고가 바뀌었는지, 본문에 옮겨 적으라고 한 문장.
- 리뷰어가 사실을 잘못 읽은 곳이 있으면 따로 밝힌다(리뷰어의 오독도 글의 문제일 수 있다).

리뷰의 지적을 원고에 반영하는 일은 사용자가 정한 뒤에 한다. 리뷰 결과를 받았다고 곧바로 원고를 고치지 않는다.

### 주의

- 1단계에서 리뷰어에게 주는 것은 PDF와 프롬프트뿐이다. 요약, 이전 리뷰, 저자의 해명을 주면 블라인드가 아니다. 저자의 응답은 2단계에서만 준다.
- 같은 PDF로 여러 번 돌리면 판정이 조금씩 다르다. 회차를 비교할 때는 점수 하나보다 되풀이되는 지적을 본다.
- 2부의 점수는 `blind/prompt.md`의 채점 기준(90 이상, 75–89, 60–74, 60 미만)으로 읽는다.

## 카드 색 (빌드 스크립트가 자동 적용)

| 색 | 그룹 | 기준 |
|----|------|------|
| 파랑 | 논리·구조 | C1 논리성, C2 두괄식, C8 절 내부 흐름 |
| 빨강 | 질문 회수 | C9 질문 회수, C10 기여–결과 대응 |
| 노랑 | 읽힘 | C3 비전문가 접근성, C4 단어 선택, C6 압축도, C7 연결성 |
| 보라 | AI 문체 | C5 AI 문체 |

우선순위 뱃지: ★ 최우선(글 전체 이해를 막음) · ▲ 중요(해당 절 이해를 막음) · 없음(다듬으면 좋음)

## 트러블슈팅

| 증상 | 해결 |
|------|------|
| `phrase not found` | Workflow 4단계 |
| `scores must cover ids 1-10` | 에이전트 A에게 빠진 기준을 채우게 한다 |
| 카드 잘림 | 페이지당 카드 수를 줄이거나 rewrite를 150자 이내로 줄이게 한다 |
| 한글 깨짐 | `--fontfile`로 CJK TTF 지정 (기본 `~/.fonts/NanumGothic.ttf`, 없으면 자동 다운로드) |
| HTML 페이지에 색 블록이 번짐 | CSS에 `background-color`를 넣지 말 것 (fitz.Story가 모든 페이지에 다시 칠함) |

## 파일

- `agents/readability.md`: 에이전트 A 지시문 (10개 기준, 점수 구간, 카드 규칙, JSON 스키마)
- `agents/quality.md`: 에이전트 B 지시문 (VENUE 프로필, 리뷰 5개 항목, JSON 스키마)
- `build_review_pdf.py`: 두 JSON + 원고 → 리뷰 PDF
- `example_readability.json`, `example_quality.json`: 스키마 예시
- `blind/prompt.md`: 블라인드 모드 리뷰어 프롬프트 (1부 심사 + 2부 글 평가 열 영역)
