#!/usr/bin/env python3
"""fetch_transcript.py - 영상·팟캐스트 URL의 메타데이터와 자막을 받아 읽기 좋은 대본으로 만든다.

    fetch_transcript.py URL --out DIR [--block 60]

DIR/meta.json 과 DIR/transcript.md 를 쓴다.
exit 0: 대본을 만들었다(2분 넘게 비는 구간은 meta.json의 transcript.gaps에 적는다) / 2: 대본을 못 만들었다(meta.json만 쓴다) / 1: 영상 정보를 못 받았다.

자막은 영상의 원래 언어를 우선한다: 사람이 올린 자막 → 자동 생성 자막 → 다른 언어의 사람이 올린 자막.
자동 번역 자막은 쓰지 않는다(원문과 달라질 수 있다).
자막이 하나도 없으면(팟캐스트 등) 음성을 받아 Whisper로 받아쓴다. Apple Silicon과 uvx가 필요하고,
처음 한 번 모델(약 1.6GB)을 내려받는다. 한 시간 분량에 몇 분이 걸린다.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

FALLBACK_LANGS = ("ko", "en")  # 원래 언어의 자막이 없을 때 찾는 사람이 올린 자막
WHISPER_MODEL = "mlx-community/whisper-large-v3-turbo"
LOOP_RATIO = 2.4  # Whisper가 "받아쓰기 실패"로 보는 압축률. 같은 말만 되풀이한 구간은 7을 넘는다
GAP_SEC = 120  # 대본이 이보다 오래 비면 빈 구간으로 알린다


def yt_dlp_cmd() -> list[str]:
    """YouTube는 오래된 yt-dlp를 자주 막는다. uvx가 있으면 매번 최신판을 쓴다."""
    if shutil.which("uvx"):
        return ["uvx", "--quiet", "--from", "yt-dlp@latest", "yt-dlp"]
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    raise SystemExit("yt-dlp가 없다. `brew install uv`(권장) 또는 `brew install yt-dlp`로 설치한다.")


def stamp(sec: float) -> str:
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def base_lang(code: str) -> str:
    return code.split("-")[0].lower()


def pick_track(info: dict) -> tuple[str, str] | None:
    """Return ("manual" | "auto", 자막 키) or None."""
    manual = {k: v for k, v in (info.get("subtitles") or {}).items() if k != "live_chat"}
    auto = info.get("automatic_captions") or {}
    orig = info.get("language") or next((k[:-5] for k in auto if k.endswith("-orig")), None)
    if orig:
        base = base_lang(orig)
        same = sorted((k for k in manual if base_lang(k) == base), key=lambda k: (k != orig, k != base, k))
        if same:
            return "manual", same[0]
        for key in (f"{base}-orig", orig, base):
            if key in auto:
                return "auto", key
    for lang in FALLBACK_LANGS:
        for key in sorted(manual):
            if base_lang(key) == lang:
                return "manual", key
    if manual:
        return "manual", sorted(manual)[0]
    return None


def parse_json3(data: dict) -> list[tuple[float, str]]:
    """YouTube json3 자막 → (시작 초, 한 줄) 목록. 자동 자막의 빈 줄바꿈 이벤트는 버린다."""
    lines = []
    for event in data.get("events", []):
        text = "".join(seg.get("utf8", "") for seg in event.get("segs") or [])
        text = " ".join(text.split())
        if text:
            lines.append((event.get("tStartMs", 0) / 1000, text))
    return lines


def transcribe(ytdlp: list[str], common: list[str], info_path: Path, out: Path, language: str | None):
    """자막이 없을 때: 음성을 받아 mlx-whisper로 받아쓴다. Return (줄 목록, 언어) or None."""
    if not shutil.which("uvx"):
        print("음성 받아쓰기에는 uvx가 필요하다(`brew install uv`).", file=sys.stderr)
        return None
    args = [a for a in common if a != "--skip-download"]
    args[args.index("-o") + 1] = str(out / "audio.%(ext)s")
    r = run([*ytdlp, *args, "--load-info-json", str(info_path), "-f", "bestaudio/best"])
    audio = next((f for f in sorted(out.glob("audio.*")) if f.suffix not in {".json", ".part"}), None)
    if audio is None:
        print(f"음성을 받지 못했다:\n{r.stderr.strip()[-400:]}", file=sys.stderr)
        return None
    cmd = ["uvx", "--quiet", "--from", "mlx-whisper", "mlx_whisper", str(audio), "--model", WHISPER_MODEL,
           "--output-format", "json", "--output-dir", str(out), "--output-name", "whisper", "--verbose", "False",
           # 앞 구간의 받아쓰기를 다음 구간의 힌트로 주면, 한 번 헛돌기 시작한 문장이 끝까지 되풀이된다.
           "--condition-on-previous-text", "False"]
    if language:
        cmd += ["--language", base_lang(language)]
    r = run(cmd)
    result = out / "whisper.json"
    audio.unlink()
    if not result.exists():
        print(f"받아쓰기에 실패했다:\n{r.stderr.strip()[-400:]}", file=sys.stderr)
        return None
    data = json.loads(result.read_text(encoding="utf-8"))
    return drop_repeats(whisper_lines(data.get("segments", []))), data.get("language") or language or "?"


def whisper_lines(segments: list[dict]) -> list[tuple[float, str]]:
    """Whisper 조각 → (시작 초, 한 줄). 같은 말만 되풀이해 압축률이 치솟은 구간은 지어낸 것이라 통째로 버린다."""
    return [(seg["start"], " ".join(seg["text"].split())) for seg in segments
            if seg["text"].strip() and seg.get("compression_ratio", 0) <= LOOP_RATIO]


def drop_repeats(lines: list[tuple[float, str]]) -> list[tuple[float, str]]:
    """Whisper는 조용한 구간에서 같은 문장을 되풀이해 지어내곤 한다. 바로 앞과 같은 줄은 버린다."""
    out: list[tuple[float, str]] = []
    for sec, text in lines:
        if not out or out[-1][1] != text:
            out.append((sec, text))
    return out


def find_gaps(lines: list[tuple[float, str]], duration: float, limit: int = GAP_SEC) -> list[tuple[int, int]]:
    """대본에 말이 없는 구간 (시작 초, 끝 초). 받아쓰기가 헛돌았거나 끊기면 이렇게 빈다."""
    marks = [0, *(int(sec) for sec, _ in lines), int(duration or lines[-1][0])]
    return [(a, b) for a, b in zip(marks, marks[1:]) if b - a >= limit]


def render(meta: dict, lines: list[tuple[float, str]], block: int) -> str:
    """대본을 챕터 제목 아래 `block`초 단위 문단으로 묶는다. 문단 앞에 시작 시각을 붙인다."""
    t = meta["transcript"]
    out = [f"# {meta['title']}", "",
           f"채널: {meta['channel']} · 게시일: {meta['upload_date']} · 길이: {meta['duration']} · "
           f"자막: {t['source']} ({t['lang']})", f"URL: {meta['url']}", ""]
    chapters = list(meta["chapters"])
    para_start, para = None, []

    def flush():
        nonlocal para_start, para
        if para:
            out.extend([f"[{stamp(para_start)}] " + " ".join(para), ""])
        para_start, para = None, []

    for sec, text in lines:
        while chapters and sec >= chapters[0]["start"]:
            flush()
            ch = chapters.pop(0)
            out.extend([f"## [{ch['stamp']}] {ch['title']}", ""])
        if para_start is not None and sec - para_start >= block:
            flush()
        if para_start is None:
            para_start = sec
        para.append(text)
    flush()
    return "\n".join(out)


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--block", type=int, default=60, help="대본 한 문단의 길이(초)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ytdlp = yt_dlp_cmd()
    common = ["--no-playlist", "--skip-download", "-o", str(args.out / "source.%(ext)s")]

    r = run([*ytdlp, *common, "--write-info-json", "--", args.url])
    info_path = args.out / "source.info.json"
    if r.returncode != 0 or not info_path.exists():
        print(f"영상 정보를 받지 못했다:\n{r.stderr.strip()[-800:]}", file=sys.stderr)
        return 1
    info = json.loads(info_path.read_text(encoding="utf-8"))

    date = info.get("upload_date") or ""
    meta = {
        "id": info.get("id"),
        "title": info.get("title") or "",
        "channel": info.get("channel") or info.get("uploader") or info.get("series") or "",
        "series": info.get("series"),
        "episode": info.get("episode_number"),
        "creator": info.get("creator"),
        "upload_date": f"{date[:4]}-{date[4:6]}-{date[6:]}" if len(date) == 8 else "",
        "duration_sec": int(info.get("duration") or 0),
        "duration": "{:02d}:{:02d}:{:02d}".format(*(lambda s: (s // 3600, s % 3600 // 60, s % 60))(int(info.get("duration") or 0))),
        "url": info.get("webpage_url") or args.url,
        # 시각 링크 틀. {sec}에 초를 넣는다. YouTube가 아니면 None이고 노트에는 링크 없이 [mm:ss]만 쓴다.
        "time_url": f"https://www.youtube.com/watch?v={info.get('id')}&t={{sec}}s" if info.get("extractor_key") == "Youtube" else None,
        "language": info.get("language"),
        "chapters": [{"start": int(c["start_time"]), "stamp": stamp(c["start_time"]), "title": c.get("title", "")}
                     for c in info.get("chapters") or []],
        "description": info.get("description") or "",
        "transcript": {"source": "none", "lang": None},
    }

    lines: list[tuple[float, str]] = []
    track = pick_track(info)
    if track:
        kind, key = track
        flag = "--write-subs" if kind == "manual" else "--write-auto-subs"
        r = run([*ytdlp, *common, "--load-info-json", str(info_path), flag, "--sub-langs", key, "--sub-format", "json3"])
        sub_path = args.out / f"source.{key}.json3"
        if sub_path.exists():
            lines = parse_json3(json.loads(sub_path.read_text(encoding="utf-8")))
        else:
            print(f"자막 {key}를 json3로 받지 못했다:\n{r.stderr.strip()[-400:]}", file=sys.stderr)
    if not lines and not track:
        print("자막이 없어 음성을 받아쓴다. 몇 분 걸린다.", file=sys.stderr)
        heard = transcribe(ytdlp, common, info_path, args.out, info.get("language"))
        if heard:
            lines, key = heard
            kind = "whisper"
    if lines:
        meta["transcript"] = {"source": kind, "lang": key, "lines": len(lines),
                              "chars": sum(len(t) for _, t in lines), "last_stamp": stamp(lines[-1][0]),
                              "gaps": [f"{stamp(a)}~{stamp(b)}" for a, b in find_gaps(lines, meta["duration_sec"])]}
        (args.out / "transcript.md").write_text(render(meta, lines, args.block), encoding="utf-8")

    (args.out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    t = meta["transcript"]
    print(f"제목: {meta['title']}\n채널: {meta['channel']} · 게시일: {meta['upload_date']} · 길이: {meta['duration']} · 챕터 {len(meta['chapters'])}개")
    if not lines:
        print("대본: 없음(자막도 없고 받아쓰기도 못 했다). meta.json만 썼다.")
        return 2
    print(f"대본: {t['source']} ({t['lang']}), {t['chars']}자, 마지막 시각 {t['last_stamp']}")
    if t["gaps"]:
        print(f"대본이 비는 구간: {', '.join(t['gaps'])}")
    print(f"출력: {args.out}/meta.json, transcript.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
