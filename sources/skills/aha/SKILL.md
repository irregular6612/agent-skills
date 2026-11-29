---
name: aha
description: Use when the user says they just realized or learned something ("aha", "이거 aha로 남겨줘", "오늘 깨달은 거 기록해줘") and wants it recorded in their second brain (gbrain) as a concept page entry. Writes a short public blog post only when the user also asks for one.
---

# Aha

Record one genuine learning from the current conversation in the user's second brain (gbrain), attached to the concept it is about. The call itself is the signal that the user learned something; the job is to capture it with enough context to be useful months later.

## Scope

- Use the current conversation. If the user says what they learned, that statement is the primary evidence. If they name an earlier day or session, read only that.
- One call records one idea. If the user names several, record each separately.
- No scheduled or automatic run. `scripts/daily.py` and `scripts/collect.py` are kept but paused; do not run them unless the user explicitly asks.

## 1. Pin down the idea

Identify the one idea the user worked through. Prefer an explicit correction, a question that got answered, or a changed understanding. Do not invent a result, number, citation, or realization the conversation does not support. If the conversation has no clear learning, say so and ask the user what they meant instead of writing a guess.

Collect four things for the record:

- **깨달은 것**: the idea in one sentence, answer first.
- **원래 이해**: what the user believed or assumed before. Write `없음` if they simply did not know.
- **맥락**: what the user was doing when it came up (project, task, paper).
- **연결**: related existing brain pages (projects, other concepts), found in step 2.

## 2. Find the concept page

Use the gbrain MCP tools (`search`, `get_page`, `add_timeline_entry`, `put_page`; in Codex find them by name).

1. `search` for the concept by its usual names, the formal term, and synonyms joined with OR. Also check `concepts/` hits from the user's own wording.
2. If a page about the same concept exists (`concepts/<slug>` or a project page where the idea clearly belongs), use it. Read it with `get_page` before writing.
3. Only if nothing fits, create a new concept page (step 3b). Do not create a page per aha; a concept page collects every aha about that concept.

## 3. Write

### 3a. Existing page: add a timeline entry

Call `add_timeline_entry` on the page:

- `date`: today (Asia/Seoul), `YYYY-MM-DD`.
- `summary`: `aha: <깨달은 것, one line>`. The `aha:` prefix lets the user find all of them later with `search "aha:"`.
- `detail`: `원래 이해: … / 맥락: … / 연결: [[slug]], …` in Korean, two or three short sentences.
- `source`: the harness and date, e.g. `Claude Code session 2026-11-29 (<project or repo name>)`. Add the session id if it is known.

If the new understanding contradicts the page's `## 지금의 결론`, also update that section with `put_page` (complete content, `expected_revision` from the read). Keep everything else on the page unchanged. If it only adds to the conclusion, the timeline entry is enough.

### 3b. No page: create one

`put_page` with slug `concepts/<english-kebab-slug>` and this content:

```markdown
---
type: concept
title: <개념 이름 (한국어, 원어 병기)>
tags:
  - aha
---

## 지금의 결론

<깨달은 것을 두괄식으로 2–4문장. 원래 이해와 무엇이 다른지 포함.>

## 근거

- <맥락: 어떤 작업·논문·대화에서 나왔는지. 경로나 링크가 있으면 그대로.>
```

Then add the timeline entry exactly as in 3a, so every aha has a dated entry.

### Rules

- Korean prose; keep proper nouns, code, paths, and terms in the original.
- Do not write keys, tokens, passwords, or other people's private details.
- Do not edit pages under `conversations/`, `imported/`, `ops/`, or anything outside the brain (`Public/`, `_wiki/`).
- Never delete pages or timeline entries.

## 4. Report

Tell the user in two or three lines: which page was used or created (slug), the summary line written, and the related pages linked. If the write is still pending, say so; do not claim it was saved.

## Optional: blog post

Only when the user also asks for a post ("글로도 써줘"). Derive it from the recorded entry, not from the raw conversation:

- Korean a 12-year-old can follow. A short title and 2–4 short sentences, answer in the first sentence, one concrete example only if it helps. No preamble, motivational ending, hashtags, or unexplained jargon.
- Remove secrets, local paths, personal or third-party identifiers, unpublished research details, private messages, and copied transcript or code. If removing them destroys the idea, say the idea cannot be published and stop.
- Show `# 제목` and the post in chat. Publishing is a separate step the user must ask for; never claim publication from a draft.
