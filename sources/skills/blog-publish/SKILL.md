---
name: blog-publish
description: >-
  `publish: ready`로 표시된 논문 노트만 블로그(Quartz, blog-content 저장소)에 올린다. 먼저 목록을 보여 주고,
  사용자가 확인한 뒤에만 커밋·push한다. 트리거 — 올려, 블로그에 올려, 노트 올려줘, publish.
  노트 내용 수정·`publish` 값 변경은 이 스킬이 하지 않는다.
---

# blog-publish — ready 노트만 블로그에 올리기


> **잠금 (2026-12-24까지)**: 사용자 결정(2026-11-24)으로 논문 노트 공개가 잠겨 있다. `run`은 이 날짜 전에는 올리지 않고 끝나며, Public 저장소의 `pre-push` 훅도 `AI/Papers/`를 바꾸는 push를 막는다. 이 기간에 "올려"를 들으면 `list` 결과만 보여 주고 잠금 사실을 알린다. 잠금은 사용자가 직접 풀라고 할 때만 푼다.
## 왜 이렇게 하나

블로그는 `blog-content` 저장소의 origin/master에 있는 모든 노트를 그대로 보여 준다. Quartz는 `publish` 값을 보지 않는다.
그래서 무엇이 공개될지는 **무엇을 push하느냐**로만 정해진다. 규칙은 둘이다.

- 자동으로는 아무것도 올리지 않는다. 사용자가 "올려"라고 할 때만 올린다.
- `publish: ready`인 노트와 그 그림(`assets/<slug>/`)만 올린다. `publish`는 사용자가 정한다. 이 스킬은 바꾸지 않는다.

스크립트는 로컬 master를 push하지 않는다. origin/master 위에 ready 노트만 더한 커밋 하나를 만들어 push한다.
로컬 master에는 아직 올리지 않은 작업(예: v1 노트 보관 커밋)이 있어서, 그대로 push하면 블로그의 옛 노트가 사라진다.

## 실행

```bash
PUB="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/obsidian-notes/Public"
python3 "$PUB/_tools/publish_ready.py" list            # 1. 목록
python3 "$PUB/_tools/publish_ready.py" run --dry-run   # 2. 올라갈 파일
python3 "$PUB/_tools/publish_ready.py" run             # 3. 사용자 확인 뒤에만
```

1. `list`를 돌리고 결과를 사용자에게 그대로 보여 준다. 줄마다 `PASS|FAIL`, `new|changed|same`(블로그와 비교), 노트 경로, 그림 수가 나온다.
2. `run --dry-run`으로 커밋될 파일 목록을 보여 주고 "이대로 올릴까요?"라고 묻는다.
3. 사용자가 분명히 "응/올려"라고 답했을 때만 `run`을 실행한다. 답이 없거나 애매하면 실행하지 않는다.
4. 끝나면 커밋 해시와 올린 노트 수를 알린다. 블로그 빌드는 push 뒤 GitHub Actions가 몇 분 안에 한다.

## 결과 읽기

- `publish: ready 노트가 없다.` — 올릴 것이 없다. 사용자가 Obsidian에서 노트의 `publish`를 `ready`로 바꿔야 한다고만 알린다.
- `FAIL` 노트는 자동으로 빠진다. 실패 이유(`FAIL ...` 줄)를 보여 주고, 고치는 것은 사용자나 paper-driller에 맡긴다.
- `same` 노트는 이미 블로그와 같아 다시 올리지 않는다.
- `WARN 블로그에 없는 노트로 가는 링크` — 올리면 그 링크가 블로그에서 깨진다. 사용자에게 알리고 그래도 올릴지 묻는다.
- `git ... 실패` — push가 거절되었거나 네트워크 문제다. 메시지를 그대로 전하고 다시 시도하지 않는다.

## 하지 않는 것

- 로컬 master를 push하거나 `git push --force`를 하지 않는다.
- 노트 내용이나 frontmatter(`publish` 포함)를 고치지 않는다.
- 사용자 확인 없이 `run`을 실행하지 않는다. `--dry-run`과 `list`는 언제든 돌려도 된다.
