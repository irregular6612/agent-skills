---
name: concept-note
description: 개념 1개를 설명하는 Obsidian 개념 노트(type concept — AI/Concepts, Mathematics, Statistics, Information-Theory, Reinforcement Learning, 교양 등)를 교과서·원 논문을 근거로 쓰거나 고친다. 만든 뒤에는 사람이 읽고 고치며 Verified로 검수한다. frontmatter는 여섯 키(type, Verified, Reading-Status, Topic, Comment, linked-bases)로 통일한다. 트리거 — 개념 정리해줘, 개념 노트 만들어줘, concept 노트, 이 개념 설명 노트, ○○ 개념으로 옮겨줘, concept note. 논문 1편 노트는 paper-driller, 책은 book-note, 영상은 media-note.
---

# concept-note

개념 노트는 개념 하나를 고등학생도 따라올 수 있게 설명한다. 모델이 노트를 쓰면 사용자가 읽고 직접 고친다. 다 고친 노트는 사용자가 `Verified`를 `✅ Done`으로 바꾼다. 이 스킬은 노트를 아래 형식으로 쓰고 검사하는 데까지만 한다.

Vault 루트: `~/Library/Mobile Documents/iCloud~md~obsidian/Documents/obsidian-notes` (아래 경로는 모두 여기 기준).

## 언제 쓰나

- 새 개념 노트: "○○ 개념 정리해줘", "○○ concept 노트 만들어줘".
- 다른 곳에 있던 개념 메모를 개념 노트로 옮길 때(예: 논문 폴더에 `type: paper`로 잘못 들어 있던 개념 메모).
- 기존 개념 노트 보강·정정: 사용자가 고쳐 달라고 한 부분만 고친다.

쓰지 않는 경우: 논문 1편 요약(`type: paper` → paper-driller), 책(`type: book` → book-note), 영상·팟캐스트(`media-note`), `Public/Labs/`·`Public/4-2/`의 연구·수업 문서.

## 먼저 읽을 것

1. vault `CLAUDE.md`, `_wiki/SCHEMA.md`의 `### concept` 절.
2. `references/template.md` — frontmatter·본문 뼈대와 기존 노트 정리 규칙. **쓰기 전에 반드시 연다.**
3. 형식 예시(사용자가 검수를 끝낸 노트): `Public/AI/Concepts/ZFNet.md`, `Public/Reinforcement Learning/Reinforcement Learning.md`.

## 1. 중복 확인과 자리 정하기

```bash
cd "<vault>"
ls Public/AI/Concepts | grep -i "<개념 일부>"
grep -rl -i "<개념 이름>\|<약어>" Public --include='*.md' | grep -v -E '/(4-2|Labs)/'
```

같은 개념의 노트가 있으면 새로 만들지 말고 그 노트를 보강한다(사용자에게 알린다). 없으면 영역 폴더에 둔다.

| 영역 | 폴더 |
| --- | --- |
| 딥러닝·ML 개념, 모델 구조 | `Public/AI/Concepts/` |
| 수학 | `Public/Mathematics/` |
| 통계 | `Public/Statistics/` |
| 정보이론 | `Public/Information-Theory/` |
| 강화학습 | `Public/Reinforcement Learning/` |
| 심리·뇌·철학 개념 | `Public/Psychology/`, `Public/Neuroscience/`, `Public/Philosophy/` |
| 긴 입문 학습 노트 | `Public/교양/` |

파일 이름은 개념 이름이다. 약어는 괄호로 붙인다: `Variational AutoEncoder(VAE).md`, `Sparse AutoEncoder(SAE).md`. 하위 폴더를 새로 만들지 않는다(2026-12-06에 옛 주제별 하위 폴더를 모두 없앴다). 그림은 그 영역 폴더의 `assets/`에 둔다.

## 2. 조사

- 교과서와 원 논문을 먼저 쓴다(예: Goodfellow 외 *Deep Learning*, Sutton & Barto, 원 논문). 강의 노트·공식 문서가 다음이다. 블로그는 보조로만 쓴다.
- 서지(저자·연도·제목·장/절·URL 또는 DOI)는 실제로 확인한 것만 쓴다. 확인하지 못한 서지와 수치는 넣지 않는다.
- vault에 그 개념을 쓰는 논문 노트가 있으면 읽고 설명이 어긋나지 않게 맞춘다(고치지는 않는다).

## 3. 작성

`references/template.md`의 뼈대를 그대로 쓴다. 핵심:

- frontmatter 키와 순서: `type → Verified → Reading-Status → Topic → Comment → linked-bases`. 다른 키는 붙이지 않는다.
  - 새 노트: `Verified:` 아래 `  - ☑️ Not Started`.
  - `Reading-Status`: 사용자가 이 노트를 읽었는지(사람 값). 모든 개념 노트에 둔다(2026-12-07부터, 교양 노트만이 아니다). 새 노트는 `  - ☑️ Not Started`.
  - `Topic`: 키워드 목록. `Comment`: 한 줄 정의(카탈로그 요약 줄로 쓰인다). `linked-bases`: 실재하는 `.base`만.
- 본문(H1 제목 없음, 파일 이름이 제목):
  1. `> [!summary]` 1~3문장: 무엇이고 왜 쓰는지.
  2. `> [!note] 조금 더 정확히` (선택): 요약이 단순화한 부분을 바로잡는다.
  3. `## 직관`: 비유 하나 또는 작은 예 하나.
  4. 본문 절: 개념에 맞게 정한다. 보통 `## 정의와 형식화`(수식은 `$$` 블록, 기호표) → `## 예시` → `## 흔한 오해와 한계`. 모델 구조라면 "무엇을 바꿨나"처럼 개념에 맞는 절 이름을 쓴다.
  5. `## 관련 개념`: vault에 **실재하는** 노트만, 각 한 줄 설명.
  6. `## 출처`: 번호 목록. 본문 문장 안에 `[1]`, `([1], [3])` 같은 인라인 출처 번호를 넣지 않는다(2026-12-06 사용자 요청).
- 문체: 쉬운 한국어, "~이다/~한다"체, 한 문장에 한 생각. 전문어는 처음 나올 때 괄호나 짧은 문장으로 풀이한다. 비유는 개념 하나에 하나만.
- 사용자가 직접 쓴 부분(사용자 callout, 메모, 형광펜, 구어체 문장, 사용자 이미지)은 글자 하나 바꾸지 않는다. 구조를 정리할 때는 위치만 옮긴다.

## 4. 검증과 배선

1. 형식 검사:
   ```bash
   python3 {스킬폴더}/scripts/check_concept_note.py "<노트 경로>"   # {스킬폴더} = 이 SKILL.md가 있는 폴더
   ```
   FAIL은 고친다. WARN은 이유를 확인한다(옛 노트의 본문 형식 차이는 WARN이다).
2. 새 노트의 모든 `[[링크]]`가 실제 파일로 풀리는지 확인한다.
3. vault 파이프라인:
   ```bash
   cd "<vault>"
   python3 Public/_tools/build_catalog.py
   python3 Public/_tools/lint.py
   python3 Public/_tools/quality_queues.py
   cd Public/_tools && python3 -m pytest -q
   ```
4. `_wiki/log.md` 끝에 `## [YYYY-MM-DD] ingest | <개념 이름>` 항목(위치, 연결한 노트, 출처 수).

## 5. 사람이 가진 값

`Verified`, `Reading-Status`, 사용자가 쓴 본문은 사람의 값이다.

- 노트를 썼거나 고쳤다는 이유로 `Verified`를 바꾸지 않는다. 사용자가 명시적으로 바꿔 달라고 할 때만 바꾸고, 키 줄과 그 아래 `  - ` 줄을 통째로 바꾼다.
- `Verified: ✅ Done`인 노트는 요청이 없으면 본문을 고치지 않는다. 요청받아 고치면 "다시 검수가 필요하다"고 알린다.
- 본문이 틀렸다는 근거를 찾으면 고치기 전에 사용자에게 알린다.

## 하지 말 것

- 다른 노트의 frontmatter나 본문을 함께 고치지 않는다. 기존 노트 일괄 정리는 사용자가 요청할 때만 template.md의 "기존 노트 정리 규칙"대로 한다.
- `title`, `description`, `tags`, `Review-Date`, `Author`, `URL`, `paper`, `note-type` 같은 옛 키를 새로 붙이지 않는다.
- 서지·수치·인용을 지어내지 않는다.
