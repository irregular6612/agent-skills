#!/usr/bin/env python3
"""Check concept notes (Obsidian vault, type: concept; skill concept-note) against the note format.

Read-only. Standard library only.

Usage:
  check_concept_note.py NOTE.md [NOTE.md ...]
  check_concept_note.py --scan "<vault>/Public"     # every type: concept note (4-2/, Labs/ skipped)
  options: --quiet (only FAIL/WARN lines), --summary (counts only)

FAIL = frontmatter breaks the format (keys, order, list values, human-owned enums).
WARN = body differs from the template (H1, summary callout first, last two sections,
inline citation numbers, old section names). Old notes are expected to have WARNs.
Files without `type: concept` are SKIP.

Exit code: 0 = no FAIL, 1 = at least one FAIL, 2 = usage error.
"""
import argparse
import re
import sys
from pathlib import Path

KEYS = ["type", "Verified", "Reading-Status", "Topic", "Comment", "linked-bases"]
REQUIRED = {"type", "Verified", "Reading-Status"}
LIST_KEYS = {"Verified", "Reading-Status", "Topic", "linked-bases"}
STATUS = {"☑️ Not Started", "▶️ In progress", "✅ Done"}
OLD_KEYS = {"title", "description", "tags", "Review-Date", "Author", "URL", "paper", "note-type", "Word_Src",
            "Feature", "Advantage", "Disadvantage", "linked-canvas", "Created", "updated", "date"}
LAST_SECTIONS = ["관련 개념", "출처"]
OLD_SECTION_NAMES = {"관련 노트": "관련 개념", "함께 볼 노트": "관련 개념", "관련 문서": "관련 개념"}
INLINE_CITE = re.compile(r"\(\[\d+\](?:,\s*\[\d+\])*\)|(?<![\[\w])\[\d+\](?!\()")
SKIP_DIRS = {"4-2", "Labs", "_tools", "_generated"}
FM_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)\Z", re.S)


def parse_frontmatter(text):
    """Top-level keys with scalar or '- item' list values. Returns (items, body) or (None, text)."""
    m = FM_RE.match(text)
    if not m:
        return None, text
    items, cur = [], None
    for line in m.group(1).split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        km = re.match(r"^([^\s\-#][^:]*):(.*)$", line)
        if km:
            val = km.group(2).strip()
            cur = [km.group(1).strip(), val if val else None, val == ""]
            items.append(cur)
            continue
        lm = re.match(r"^\s+-\s*(.*)$", line)
        if lm and cur is not None:
            if not isinstance(cur[1], list):
                cur[1] = []
            cur[1].append(lm.group(1).strip().strip("\"'"))
    return [(k, v) for k, v, _ in items], m.group(2)


def check_text(text, path=""):
    """Return (status, fails, warns). status: SKIP | PASS | WARN | FAIL."""
    items, body = parse_frontmatter(text)
    if items is None or dict(items).get("type") != "concept":
        return "SKIP", [], []
    fails, warns = [], []
    keys = [k for k, _ in items]
    fm = dict(items)
    dups = sorted({k for k in keys if keys.count(k) > 1})
    if dups:
        fails.append(f"키 중복: {', '.join(dups)}")
    for k in REQUIRED - set(keys):
        fails.append(f"필수 키 없음: {k}")
    extra = [k for k in keys if k not in KEYS]
    if extra:
        old = [k for k in extra if k in OLD_KEYS]
        fails.append(f"규격 밖 키: {', '.join(extra)}" + (" (옛 키 — template.md 3절대로 정리)" if old else ""))
    known = [k for k in keys if k in KEYS]
    if known != sorted(known, key=KEYS.index):
        fails.append(f"키 순서가 다름: {' → '.join(known)} (규격: {' → '.join(KEYS)})")
    if keys and keys[0] != "type":
        fails.append("type이 맨 앞이 아님")
    for k in LIST_KEYS & set(keys):
        v = fm[k]
        if v is not None and not isinstance(v, list):
            fails.append(f"{k}는 목록으로 써야 함 (지금 한 줄 값: {v})")
    for k in ("Verified", "Reading-Status"):
        v = fm.get(k)
        if isinstance(v, list):
            bad = [x for x in v if x not in STATUS]
            if bad:
                fails.append(f"{k} 값이 규격 밖: {', '.join(bad)}")
            if len(v) != 1:
                fails.append(f"{k}는 항목 하나여야 함 (지금 {len(v)}개)")
        elif k in fm:
            fails.append(f"{k} 값이 비어 있음")
    if isinstance(fm.get("linked-bases"), list):
        bad = [x for x in fm["linked-bases"] if not re.fullmatch(r"\[\[[^\]]+\.base\]\]", x)]
        if bad:
            fails.append(f"linked-bases 항목 형식이 다름: {', '.join(bad)}")
    if isinstance(fm.get("Comment"), list):
        fails.append("Comment는 한 줄 값이어야 함")

    # body (WARN only)
    lines = body.split("\n")
    in_code = False
    h2 = []
    for line in lines:
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("# "):
            warns.append("H1 제목이 있음 (파일 이름이 제목)")
        if line.startswith("## "):
            h2.append(line[3:].strip())
    first = next((l for l in lines if l.strip()), "")
    if not re.match(r"^> \[!summary\]", first, re.I):
        warns.append("본문 첫 줄이 > [!summary] callout이 아님")
    for name in h2:
        if name in OLD_SECTION_NAMES:
            warns.append(f"옛 절 이름 '## {name}' (규격: '## {OLD_SECTION_NAMES[name]}')")
    tail = [n for n in h2[-3:] if n != "관련 논문"][-2:]  # optional '## 관련 논문' may sit between them
    if tail != LAST_SECTIONS or (h2 and h2[-1] != "출처"):
        warns.append(f"마지막 두 절이 '## 관련 개념' → '## 출처'가 아님 (지금: {' → '.join(h2[-2:]) or '절 없음'})")
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    prose = re.sub(r"\$\$.*?\$\$|\$[^$\n]+\$|`[^`\n]+`", "", prose, flags=re.S)
    src_at = prose.find("\n## 출처")
    cites = INLINE_CITE.findall(prose[:src_at] if src_at >= 0 else prose)
    if cites:
        warns.append(f"본문에 인라인 출처 번호 {len(cites)}개 (예: {cites[0]}) — 출처는 '## 출처' 목록에만")
    status = "FAIL" if fails else "WARN" if warns else "PASS"
    return status, fails, warns


def iter_notes(root):
    for p in sorted(Path(root).rglob("*.md")):
        parts = set(p.relative_to(root).parts[:-1])
        if parts & SKIP_DIRS or any(x.startswith(".") for x in parts):
            continue
        yield p


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notes", nargs="*")
    ap.add_argument("--scan")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    if not a.notes and not a.scan:
        ap.print_usage(sys.stderr)
        return 2
    paths = [Path(n) for n in a.notes] + (list(iter_notes(a.scan)) if a.scan else [])
    counts = {"PASS": 0, "WARN": 0, "FAIL": 0, "SKIP": 0}
    for p in paths:
        try:
            text = p.read_text(encoding="utf-8")
        except OSError as e:
            print(f"FAIL {p}: 읽지 못함 ({e})")
            counts["FAIL"] += 1
            continue
        status, fails, warns = check_text(text, p.as_posix())
        counts[status] += 1
        if a.summary or (status == "SKIP" and a.scan) or (a.quiet and status in ("PASS", "SKIP")):
            continue
        print(f"{status} {p}")
        for f in fails:
            print(f"  FAIL {f}")
        for w in warns:
            print(f"  WARN {w}")
    print("요약: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
