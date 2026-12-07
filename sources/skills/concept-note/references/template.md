# 개념 노트 템플릿 (concept-note)

## 1. frontmatter

키는 아래 여섯 개뿐이고 순서도 이대로다(교양 노트도 같다). 값이 없으면 `키:`만 둔다. `Verified`, `Reading-Status`, `Topic`, `linked-bases`는 Obsidian 목록 속성이라 값이 하나여도 목록으로 쓴다(SCHEMA "목록 속성").

```yaml
---
type: concept
Verified:
  - ☑️ Not Started
Reading-Status:
  - ☑️ Not Started
Topic:
  - Optimization
  - Deep Learning
Comment: 학습률을 파라미터마다 따로 조절하는 경사하강법 변형
linked-bases:
  - "[[Optimization.base]]"
---
```

교양 노트(`Public/교양/`)도 같은 규격이다.

```yaml
---
type: concept
Verified:
  - ☑️ Not Started
Reading-Status:
  - ☑️ Not Started
Topic:
  - 학술 출판
Comment: 학술지와 학회가 어떻게 다르고 어떻게 고르는지 입문
linked-bases:
  - "[[교양.base]]"
---
```

| 키 | 누가 정하나 | 값 |
| --- | --- | --- |
| `type` | 모델 | 항상 `concept` |
| `Verified` | 사람 | `☑️ Not Started` / `▶️ In progress` / `✅ Done`. 새 노트는 Not Started |
| `Reading-Status` | 사람 | 사용자가 읽었는지. 모든 개념 노트에 둔다(2026-12-07). 값은 Verified와 같은 셋. 새 노트는 Not Started |
| `Topic` | 모델 | 키워드 1~4개. 영역 이름이나 상위 개념 |
| `Comment` | 모델(사람이 고칠 수 있음) | 한 줄 정의. 마침표 없이 40자 안팎 |
| `linked-bases` | 모델 | `_wiki/bases/`에 실재하는 `.base`만, `"[[이름.base]]"` 형식 |

## 2. 본문 뼈대

H1 제목은 쓰지 않는다(파일 이름이 제목). 중간 절은 개념에 맞게 바꿔도 되지만, 맨 앞 요약과 맨 끝 두 절은 지킨다.

```markdown
> [!summary]
> <무엇인지 한 문장>. <왜 쓰는지 한 문장>.

> [!note] 조금 더 정확히
> <요약이 단순화한 부분을 바로잡는 2~4문장> (선택)

## 직관

<비유 하나 또는 아주 작은 예 하나로 3~5문장>

## 정의와 형식화

<정의 문장>

$$
<수식>
$$

| 기호 | 뜻 |
| --- | --- |
| $x$ | ... |

## 예시

<손으로 따라갈 수 있는 작은 예>

## 흔한 오해와 한계

- **<오해>**. <바른 설명>

## 관련 개념

- [[실재하는 노트]] — 한 줄 설명.

## 출처

1. 저자 (연도). *제목*, 장·절. 출판사. [링크](https://...)
```

- vault에 그 개념을 다루는 논문 노트가 있으면 `## 관련 개념`과 `## 출처` 사이에 `## 관련 논문` 절을 둘 수 있다.
- 출처는 `## 출처`의 번호 목록에만 둔다. 본문 문장 끝에 `[1]`이나 `([1], [3])`를 붙이지 않는다.
- 모델 구조·알고리즘처럼 "무엇을 바꿨나", "학습 목적함수" 같은 절이 더 맞으면 그 이름을 쓴다(ZFNet, Reinforcement Learning 노트 참고).
- 그림은 영역 폴더의 `assets/`에 두고 `![[파일명.png]]`로 넣는다.

## 3. 기존 노트 정리 규칙 (사용자가 일괄 정리를 요청할 때)

옛 노트에는 Notion 시절 키와 교양 노트용 키가 섞여 있다. frontmatter만 아래 표대로 바꾸고, 본문은 "본문으로 옮김" 줄을 덧붙이는 것 말고는 건드리지 않는다.

| 옛 키 | 처리 |
| --- | --- |
| `title` | 뺀다(파일 이름과 같다) |
| `description` | `Comment`가 비어 있으면 `Comment`로 옮긴다. 이미 있으면 뺀다 |
| `tags` | `Topic` 목록에 합친다(`concept` 같은 종류 태그는 뺀다) |
| `Topic` (한 줄 값) | 쉼표로 나눠 목록으로 바꾼다 |
| `Review-Date`, `note-type`, `Created`, `updated`, `date`, `quality-status`, `source-coverage`, `author-note`, `Category` | 뺀다 |
| `Author`, `URL`, `paper`, `parent-paper`, `source-section`, `Word_Src`, `SSRN-ID`, `Presenter` | 값이 있으면 본문 `## 출처` 끝에 bullet로 옮긴다(절이 없으면 본문 끝에 만든다). 비어 있으면 뺀다 |
| `Feature`, `Advantage`, `Disadvantage` | 값이 있으면 본문에 `## 특징과 장단점` 절을 만들어 옮긴다(`## 관련 개념`/`## 출처`가 있으면 그 앞). 비어 있으면 뺀다 |
| `linked-canvas` | 값이 있으면 본문 `## 관련 개념` 끝에 bullet로 옮긴다(절이 없으면 만든다) |
| `Reading-Status` | 있으면 값을 그대로 둔다(위치만 `Verified` 다음으로). 없으면 `Verified`가 `✅ Done`일 때 `✅ Done`, 아니면 `☑️ Not Started`로 만든다(2026-12-07 사용자 결정: 검수를 끝낸 노트는 읽은 노트다) |
| `Verified` | 그대로 둔다. 없으면 `  - ☑️ Not Started`로 만든다 |
| `Comment`, `linked-bases` | 그대로 둔다(목록 형식만 맞춘다) |

- 옮긴 뒤 본문을 원본과 비교해서, 덧붙인 줄 말고는 한 글자도 다르지 않은지 확인한다.
- `Verified: ✅ Done` 노트도 frontmatter 정리는 한다(값은 그대로). 본문을 덧붙였으면 보고에 적는다.
- `Author`·`URL`(또는 `paper`)을 가진 노트는 개념이 아니라 논문 요약일 가능성이 크다. 정리하지 말고 목록으로 보고한다. 사용자가 정한 처리: paper-driller로 논문 노트를 만들고(이미 있으면 그 노트를 쓴다), 개념 노트에서 사용자가 쓴 메모만 논문 노트로 옮긴 뒤 원본은 지우고 링크를 논문 노트로 바꾼다(2026-12-06 Psychology 53개, 2026-12-07 AI 5개).
