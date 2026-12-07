#!/usr/bin/env python3
"""media_note.py - 영상·팟캐스트 노트(media-v1) 검사기. 규격은 references/note-spec.md.

    media_note.py check NOTE [--previous OLD]   # exit 0 통과 / 2 위반 / 1 사용 오류
    media_note.py count NOTE                    # 절별 단어 수·항목 수와 상한
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TEMPLATE = "media-v1"
KEYS = ["type", "Verified", "Reading-Status", "Speaker", "Channel", "Published-Date", "Video-Duration", "Topic",
        "Review-Date", "Comment", "URL", "linked-bases", "template-id", "source-coverage",
        "quality-status", "publish"]
HUMAN_KEYS = ("Verified", "Reading-Status", "publish")  # 사람 소유. 다시 생성해도 값이 그대로여야 한다.
COVERAGE = {"transcript-manual", "transcript-auto", "partial"}

# 길이 한도. 단어는 띄어쓰기로 나눈 어절이다. 값을 바꾸면 references/note-spec.md 2절도 같이 고친다.
SECTIONS = ["한눈에", "목차", "핵심 내용", "언급된 자료", "주의", "Wiki 연결"]
WORD_LIMITS = {"한눈에": 90, "주의": 60}   # 절 전체 단어 수 (한눈에의 키워드 줄은 세지 않는다)
TOTAL_WORDS = 700                           # 본문 합계 (내 메모 제외)
TOC_ROWS = (3, 15)                          # 목차 행 수
TOC_CELL_WORDS = 15                         # 목차 내용 칸 하나
POINTS = (3, 8)                             # 핵심 내용 항목 수
POINT_WORDS = 45                            # 핵심 내용 항목 하나
RESOURCES_MAX = 8                           # 언급된 자료 항목 수
WIKI_MAX = 5                                # Wiki 연결 노트 수
KEYWORDS = (3, 8)
MEMO_SECTION = "내 메모"
MEMO_LINE = "> [!memo] 메모"

STAMP_RE = re.compile(r"\[(\d{1,2}:\d{2}(?::\d{2})?)\](?:\(([^)\s]*)\))?")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def unquote(v: str) -> str:
    v = v.strip()
    return v[1:-1] if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'" else v


def split_note(text: str):
    """Return (frontmatter [(key, value)], body) or (None, text)."""
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        return None, text
    head, body = text[4:].split("\n---\n", 1)
    fm: list[list[str]] = []
    for line in head.splitlines():
        if line[:1].isspace() and fm:      # Obsidian이 목록으로 바꿔 저장한 값
            fm[-1][1] = (fm[-1][1] + " " + line.strip()).strip()
        elif ":" in line:
            key, value = line.split(":", 1)
            fm.append([key.strip(), value.strip()])
    return [(k, v) for k, v in fm], body


def sections(body: str) -> list[tuple[str, str]]:
    """AUTO:body 안의 (## 제목, 내용) 목록."""
    m = re.search(r"<!-- BEGIN AUTO:body[^>]*-->\n(.*?)<!-- END AUTO:body -->", body, re.S)
    parts = re.split(r"^## +(.+?) *$", m.group(1) if m else "", flags=re.M)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def words(text: str) -> list[str]:
    """길이를 셀 단어(어절) 목록. 메모 칸·주석·코드·이미지·표 기호·제목 기호·링크 주소·키워드 줄·목록 기호는 세지 않는다."""
    text = re.sub(r"^\*\*키워드\*\*:.*$", "", text, flags=re.M)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"!\[\[[^\]]*\]\]", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    out: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(">") or re.fullmatch(r"\|?[\s:|-]+\|?", s):
            continue
        out += [w for w in re.split(r"[\s|]+", s) if w and not re.fullmatch(r"[-—#*]+", w)]
    return out


def bullets(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.startswith("- ")]


def seconds(label: str) -> int:
    n = 0
    for part in label.split(":"):
        n = n * 60 + int(part)
    return n


def table_rows(text: str) -> list[list[str]]:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in text.splitlines() if line.strip().startswith("|")]
    return [r for r in rows[1:] if not all(re.fullmatch(r"[\s:-]*", c) for c in r)]


def memo_block(text: str) -> str:
    return "\n".join(l.rstrip() for l in text.splitlines() if l.startswith(">")).strip()


def check(path: Path, previous: Path | None = None) -> list[str]:
    err: list[str] = []
    fm, body = split_note(path.read_text(encoding="utf-8"))
    if fm is None:
        return ["FM_MISSING frontmatter가 없다"]
    keys = [k for k, _ in fm]
    d = {k: unquote(v) for k, v in fm}
    if keys != KEYS:
        err.append(f"FM_KEYS 키가 규격과 다르다. 있어야 할 순서: {', '.join(KEYS)}")
    want = {"type": {"lecture"}, "template-id": {TEMPLATE}, "source-coverage": COVERAGE,
            "quality-status": {"ready", "review"}, "publish": {"draft", "ready"}}
    for key, allowed in want.items():
        if d.get(key) not in allowed:
            err.append(f"FM_VALUE {key}: `{d.get(key)}` (허용: {' | '.join(sorted(allowed))})")
    if d.get("source-coverage") == "partial" and d.get("quality-status") != "review":
        err.append("FM_VALUE source-coverage가 partial이면 quality-status는 review여야 한다")
    for key in ("Channel", "Topic", "Comment"):
        if not d.get(key):
            err.append(f"FM_EMPTY {key}가 비어 있다")
    if not d.get("URL", "").startswith("http"):
        err.append("FM_VALUE URL이 주소가 아니다")
    if not re.fullmatch(r"\d{2}:\d{2}:\d{2}", d.get("Video-Duration", "")):
        err.append("FM_VALUE Video-Duration은 HH:MM:SS")
    if not DATE_RE.fullmatch(d.get("Review-Date", "")):
        err.append("FM_VALUE Review-Date는 YYYY-MM-DD")
    if d.get("Published-Date") and not DATE_RE.fullmatch(d["Published-Date"]):
        err.append("FM_VALUE Published-Date는 YYYY-MM-DD 또는 빈 값")

    begin = f"<!-- BEGIN AUTO:body template-id={TEMPLATE} -->"
    if body.count(begin) != 1 or body.count("<!-- END AUTO:body -->") != 1:
        err.append("BODY_MARKER AUTO:body 시작·끝 마커가 정확히 한 쌍이어야 한다")
        return err
    if not re.search(r"^# +\S", body.split(begin)[0], re.M):
        err.append("BODY_TITLE 마커 앞에 `# 제목`이 없다")
    secs = sections(body)
    names = [n for n, _ in secs]
    if names != [*SECTIONS, MEMO_SECTION]:
        err.append(f"SECTION_ORDER 절: {names} / 규격: {[*SECTIONS, MEMO_SECTION]}")
        return err
    sec = dict(secs)

    if len(re.findall(r"^\*\*핵심\*\*: *\S", sec["한눈에"], re.M)) != 1:
        err.append("OVERVIEW_CORE 한눈에 절에 `**핵심**: …` 줄이 정확히 하나 있어야 한다")
    kw = re.search(r"^\*\*키워드\*\*: *(.+)$", sec["한눈에"], re.M)
    n_kw = len([k for k in re.split(r"[·,]", kw.group(1)) if k.strip()]) if kw else 0
    if not KEYWORDS[0] <= n_kw <= KEYWORDS[1]:
        err.append(f"OVERVIEW_KEYWORDS `**키워드**: a · b · c` 줄의 키워드가 {n_kw}개 (규격 {KEYWORDS[0]}~{KEYWORDS[1]}개)")

    rows = table_rows(sec["목차"])
    if not TOC_ROWS[0] <= len(rows) <= TOC_ROWS[1]:
        err.append(f"TOC_ROWS 목차 표가 {len(rows)}행 (규격 {TOC_ROWS[0]}~{TOC_ROWS[1]}행)")
    last = -1
    for r in rows:
        m = STAMP_RE.fullmatch(r[0]) if r else None
        if len(r) != 3 or not m:
            err.append(f"TOC_ROW 행은 `| [시각] | 구간 | 내용 |` 세 칸이어야 한다: {' | '.join(r)[:60]}")
            continue
        if seconds(m.group(1)) <= last:
            err.append(f"TOC_ORDER 시각이 앞 행보다 늦지 않다: {m.group(1)}")
        last = seconds(m.group(1))
        if len(words(r[2])) > TOC_CELL_WORDS:
            err.append(f"TOC_CELL 내용 칸이 {len(words(r[2]))}단어 (상한 {TOC_CELL_WORDS}): {r[1]}")

    points = bullets(sec["핵심 내용"])
    if not POINTS[0] <= len(points) <= POINTS[1]:
        err.append(f"POINTS 핵심 내용이 {len(points)}개 (규격 {POINTS[0]}~{POINTS[1]}개)")
    for p in points:
        if not STAMP_RE.search(p):
            err.append(f"POINT_STAMP 시각이 없는 항목: {p[:50]}")
        if len(words(p)) > POINT_WORDS:
            err.append(f"POINT_WORDS 항목이 {len(words(p))}단어 (상한 {POINT_WORDS}): {p[:50]}")
    if len(bullets(sec["언급된 자료"])) > RESOURCES_MAX:
        err.append(f"RESOURCES 언급된 자료가 {len(bullets(sec['언급된 자료']))}개 (상한 {RESOURCES_MAX}개)")
    n_wiki = len(re.findall(r"\[\[[^\]]+\]\]", sec["Wiki 연결"]))
    if n_wiki > WIKI_MAX:
        err.append(f"WIKI Wiki 연결이 노트 {n_wiki}개 (상한 {WIKI_MAX}개)")

    duration = seconds(d["Video-Duration"]) if re.fullmatch(r"\d{2}:\d{2}:\d{2}", d.get("Video-Duration", "")) else None
    auto = "".join(text for name, text in secs if name != MEMO_SECTION)
    for label, url in STAMP_RE.findall(auto):
        t = re.search(r"[?&]t=(\d+)", url)
        if t and int(t.group(1)) != seconds(label):
            err.append(f"STAMP_MISMATCH [{label}]의 링크는 t={t.group(1)}초를 가리킨다")
        if duration is not None and seconds(label) > duration:
            err.append(f"STAMP_RANGE [{label}]가 영상 길이 {d['Video-Duration']}를 넘는다")

    for name, limit in WORD_LIMITS.items():
        if len(words(sec[name])) > limit:
            err.append(f"LIMIT `## {name}` {len(words(sec[name]))}단어 (상한 {limit})")
    total = sum(len(words(sec[name])) for name in SECTIONS)
    if total > TOTAL_WORDS:
        err.append(f"LIMIT 본문 합계 {total}단어 (상한 {TOTAL_WORDS})")

    if auto.count("[!memo]") or sec[MEMO_SECTION].count(MEMO_LINE) != 1:
        err.append(f"MEMO 메모 칸 `{MEMO_LINE}`는 `## {MEMO_SECTION}` 절에만, 정확히 하나")

    if previous:
        old_fm, old_body = split_note(previous.read_text(encoding="utf-8"))
        old = {k: v for k, v in old_fm or []}
        raw = {k: v for k, v in fm}
        for key in HUMAN_KEYS:
            if key in old and old[key] != raw.get(key):
                err.append(f"PREVIOUS 사람 소유 키 {key}가 바뀌었다: `{old[key]}` → `{raw.get(key)}`")
        old_memo = dict(sections(old_body)).get(MEMO_SECTION, "")
        if memo_block(old_memo) != memo_block(sec[MEMO_SECTION]):
            err.append("PREVIOUS 메모 칸 내용이 이전 노트와 다르다")
    return err


def count(path: Path) -> None:
    _, body = split_note(path.read_text(encoding="utf-8"))
    sec = {name: "" for name in SECTIONS} | dict(sections(body))
    cells = [len(words(r[2])) for r in table_rows(sec["목차"]) if len(r) == 3]
    items = [len(words(p)) for p in bullets(sec["핵심 내용"])]
    extra = {
        "목차": f"{len(cells)}행 (규격 {TOC_ROWS[0]}~{TOC_ROWS[1]}), 내용 칸 최대 {max(cells, default=0)}단어 (상한 {TOC_CELL_WORDS})",
        "핵심 내용": f"{len(items)}개 (규격 {POINTS[0]}~{POINTS[1]}), 항목 최대 {max(items, default=0)}단어 (상한 {POINT_WORDS})",
        "언급된 자료": f"{len(bullets(sec['언급된 자료']))}개 (상한 {RESOURCES_MAX})",
        "Wiki 연결": f"노트 {len(re.findall(r'\[\[[^\]]+\]\]', sec['Wiki 연결']))}개 (상한 {WIKI_MAX})",
    }
    total = 0
    for name in SECTIONS:
        n = len(words(sec[name]))
        total += n
        limit = f" / {WORD_LIMITS[name]}" if name in WORD_LIMITS else ""
        print(f"{n:>4}{limit:<6} 단어  ## {name}" + (f"  — {extra[name]}" if name in extra else ""))
    print(f"{total:>4} / {TOTAL_WORDS} 단어  합계")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("note", type=Path)
    c.add_argument("--previous", type=Path)
    sub.add_parser("count").add_argument("note", type=Path)
    args = ap.parse_args()
    if not args.note.is_file():
        print(f"파일이 없다: {args.note}", file=sys.stderr)
        return 1
    if args.cmd == "count":
        count(args.note)
        return 0
    errors = check(args.note, args.previous)
    for e in errors:
        print(f"FAIL {e}", file=sys.stderr)
    print(f"RESULT: {'FAIL' if errors else 'PASS'}")
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
