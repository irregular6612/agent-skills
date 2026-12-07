"""Tests for fetch_transcript.py and media_note.py (no network).

    python3 -m unittest sources/skills/media-note/scripts/test_media_note.py -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_transcript as ft  # noqa: E402
import media_note as mn  # noqa: E402

U = "https://www.youtube.com/watch?v=abc"
GOOD = f"""---
type: lecture
Verified: "☑️ Not Started"
Reading-Status: "☑️ Not Started"
Speaker: "A Speaker"
Channel: "A Channel"
Published-Date: "2022-03-15"
Video-Duration: "00:20:00"
Topic: "alpha, beta, gamma"
Review-Date: "2026-11-30"
Comment: "무엇에 관한 영상인지 한 구절"
URL: "{U}"
linked-bases:
template-id: media-v1
source-coverage: transcript-manual
quality-status: ready
publish: draft
---
# A Talk

<!-- BEGIN AUTO:body template-id=media-v1 -->
## 한눈에
화자가 무엇을 다루는지 말한다. 결론은 이렇다.

**핵심**: 기억할 한 문장
**키워드**: alpha · beta · gamma

## 목차
| 시각 | 구간 | 내용 |
|---|---|---|
| [00:00]({U}&t=0s) | 도입 | 질문을 제시한다 |
| [05:00]({U}&t=300s) | 본론 | 근거를 든다 |
| [15:00]({U}&t=900s) | 정리 | 결론을 말한다 |

## 핵심 내용
- **첫 주장** — 근거 한 문장. [05:00]({U}&t=300s)
- **둘째 주장** — 근거 한 문장. [10:30]({U}&t=630s)
- **셋째 주장** — 근거 한 문장. [15:00]({U}&t=900s)

## 언급된 자료
없음

## 주의
자막은 사람이 올린 것이다.

## Wiki 연결
없음

## 내 메모

> [!memo] 메모

<!-- END AUTO:body -->
"""


def check(text, previous=None):
    with tempfile.TemporaryDirectory() as tmp:
        note = Path(tmp) / "note.md"
        note.write_text(text, encoding="utf-8")
        old = None
        if previous is not None:
            old = Path(tmp) / "old.md"
            old.write_text(previous, encoding="utf-8")
        return mn.check(note, old)


def codes(errors):
    return {e.split()[0] for e in errors}


class CheckTest(unittest.TestCase):
    def test_good_note_passes(self):
        self.assertEqual(check(GOOD), [])

    def test_extra_frontmatter_key_fails(self):
        self.assertIn("FM_KEYS", codes(check(GOOD.replace("publish: draft", "publish: draft\ntags: x"))))

    def test_stamp_label_must_match_link(self):
        self.assertIn("STAMP_MISMATCH", codes(check(GOOD.replace("[10:30](" + U + "&t=630s)", "[10:30](" + U + "&t=600s)"))))

    def test_stamp_beyond_duration_fails(self):
        self.assertIn("STAMP_RANGE", codes(check(GOOD.replace("[10:30](" + U + "&t=630s)", "[25:00]"))))

    def test_toc_must_ascend(self):
        bad = GOOD.replace(f"| [05:00]({U}&t=300s) | 본론", f"| [16:00]({U}&t=960s) | 본론")
        self.assertIn("TOC_ORDER", codes(check(bad)))

    def test_point_without_stamp_fails(self):
        self.assertIn("POINT_STAMP", codes(check(GOOD.replace(f" [15:00]({U}&t=900s)\n\n## 언급", "\n\n## 언급"))))

    def test_keywords_and_limits(self):
        self.assertIn("OVERVIEW_KEYWORDS", codes(check(GOOD.replace("alpha · beta · gamma", "alpha"))))
        self.assertIn("LIMIT", codes(check(GOOD.replace("자막은 사람이 올린 것이다.", "가 " * 61))))
        self.assertIn("TOC_CELL", codes(check(GOOD.replace("근거를 든다", "가 " * 16))))
        self.assertIn("POINT_WORDS", codes(check(GOOD.replace("- **첫 주장** — 근거 한 문장.", "- **첫 주장** — " + "가 " * 45))))

    def test_counts_of_resources_and_wiki_links(self):
        many = "\n".join(f"- 자료 {i} — 이유" for i in range(9))
        self.assertIn("RESOURCES", codes(check(GOOD.replace("## 언급된 자료\n없음", "## 언급된 자료\n" + many))))
        links = "\n".join(f"- [[노트 {i}]] — 이유" for i in range(6))
        self.assertIn("WIKI", codes(check(GOOD.replace("## Wiki 연결\n없음", "## Wiki 연결\n" + links))))
        self.assertEqual(check(GOOD.replace("## Wiki 연결\n없음", "## Wiki 연결\n" + links.rsplit("\n", 1)[0])), [])

    def test_partial_coverage_needs_review(self):
        self.assertIn("FM_VALUE", codes(check(GOOD.replace("transcript-manual", "partial"))))

    def test_words_skip_urls_markers_and_keyword_line(self):
        self.assertEqual(mn.words(f"| [05:00]({U}&t=300s) | 본론 | **근거** 둘 |\n|---|---|---|"), ["[05:00]".strip("[]"), "본론", "**근거**", "둘"])
        self.assertEqual(len(mn.words("- 요약 한 줄 — 이유\n\n**핵심**: 한 줄\n**키워드**: a · b · c")), 7)

    def test_previous_keeps_memo_and_human_keys(self):
        old = GOOD.replace("> [!memo] 메모", "> [!memo] 메모\n> 내가 쓴 줄").replace('"☑️ Not Started"', '"✅ Done"')
        self.assertEqual(codes(check(GOOD, old)), {"PREVIOUS"})
        self.assertEqual(len(check(GOOD, old)), 3)  # Verified, Reading-Status, memo
        self.assertEqual(check(old, old), [])


class TranscriptTest(unittest.TestCase):
    def test_pick_track_prefers_original_language(self):
        info = {"language": "en-US", "subtitles": {"ko": [], "en": []}, "automatic_captions": {"en-orig": [], "ko": []}}
        self.assertEqual(ft.pick_track(info), ("manual", "en"))
        info["subtitles"] = {"ko": []}
        self.assertEqual(ft.pick_track(info), ("auto", "en-orig"))

    def test_pick_track_without_language(self):
        self.assertEqual(ft.pick_track({"automatic_captions": {"ko-orig": [], "en": []}}), ("auto", "ko-orig"))
        self.assertEqual(ft.pick_track({"subtitles": {"ja": [], "ko": []}}), ("manual", "ko"))
        self.assertIsNone(ft.pick_track({"subtitles": {"live_chat": []}}))

    def test_parse_json3_drops_empty_events(self):
        data = {"events": [{"tStartMs": 0}, {"tStartMs": 0, "segs": [{"utf8": "Even"}, {"utf8": " if"}]},
                           {"tStartMs": 3750, "segs": [{"utf8": "\n"}]}, {"tStartMs": 3760, "segs": [{"utf8": "the\naverage"}]}]}
        self.assertEqual(ft.parse_json3(data), [(0.0, "Even if"), (3.76, "the average")])

    def test_render_groups_by_chapter_and_block(self):
        meta = {"title": "T", "channel": "C", "upload_date": "", "duration": "00:03:00", "url": "u",
                "transcript": {"source": "auto", "lang": "en"},
                "chapters": [{"start": 0, "stamp": "00:00", "title": "Intro"}, {"start": 90, "stamp": "01:30", "title": "Main"}]}
        out = ft.render(meta, [(1, "a"), (30, "b"), (70, "c"), (95, "d")], block=60)
        self.assertIn("## [00:00] Intro\n\n[00:01] a b\n\n[01:10] c\n\n## [01:30] Main\n\n[01:35] d", out)

    def test_drop_repeats(self):
        self.assertEqual(ft.drop_repeats([(1, "a"), (2, "x"), (3, "x"), (4, "x"), (5, "b"), (6, "x")]),
                         [(1, "a"), (2, "x"), (5, "b"), (6, "x")])

    def test_whisper_lines_drop_looping_windows(self):
        segs = [{"start": 1, "text": " real  talk ", "compression_ratio": 1.6}, {"start": 30, "text": "the one who was the one who was", "compression_ratio": 26.8},
                {"start": 60, "text": " ", "compression_ratio": 1.2}, {"start": 61, "text": "back", "compression_ratio": 2.4}]
        self.assertEqual(ft.whisper_lines(segs), [(1, "real talk"), (61, "back")])

    def test_find_gaps(self):
        lines = [(5, "a"), (60, "b"), (300, "c"), (330, "d")]
        self.assertEqual(ft.find_gaps(lines, 340), [(60, 300)])
        self.assertEqual(ft.find_gaps(lines, 900), [(60, 300), (330, 900)])
        self.assertEqual(ft.find_gaps([(200, "a")], 0), [(0, 200)])

    def test_stamp(self):
        self.assertEqual((ft.stamp(149), ft.stamp(4680)), ("02:29", "1:18:00"))


if __name__ == "__main__":
    unittest.main()
