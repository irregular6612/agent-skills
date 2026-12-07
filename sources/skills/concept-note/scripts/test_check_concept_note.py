import unittest

from check_concept_note import check_text, parse_frontmatter

GOOD = """---
type: concept
Verified:
  - ☑️ Not Started
Reading-Status:
  - ☑️ Not Started
Topic:
  - Optimization
Comment: 학습률을 파라미터마다 조절하는 방법
linked-bases:
  - "[[Optimization.base]]"
---

> [!summary]
> 요약이다.

## 직관

비유 하나.

## 관련 개념

- [[Adam]] — 한 줄.

## 출처

1. Kingma & Ba (2015). *Adam*. [arXiv](https://arxiv.org/abs/1412.6980)
"""


class CheckConceptNote(unittest.TestCase):
    def test_good_note_passes(self):
        self.assertEqual(check_text(GOOD, "Public/AI/Concepts/AdaGrad.md")[0], "PASS")

    def test_not_a_concept_is_skipped(self):
        self.assertEqual(check_text(GOOD.replace("type: concept", "type: paper"))[0], "SKIP")
        self.assertEqual(check_text("no frontmatter")[0], "SKIP")

    def test_old_keys_and_order_fail(self):
        text = GOOD.replace("type: concept\n", "title: X\ntype: concept\nReview-Date: 2024-01-01\n")
        status, fails, _ = check_text(text)
        self.assertEqual(status, "FAIL")
        self.assertTrue(any("규격 밖 키: title, Review-Date" in f for f in fails))
        self.assertTrue(any("type이 맨 앞이 아님" in f for f in fails))

    def test_list_values_and_status_enum(self):
        text = GOOD.replace("Verified:\n  - ☑️ Not Started", "Verified: Done").replace(
            "Topic:\n  - Optimization", "Topic: Optimization")
        status, fails, _ = check_text(text)
        self.assertEqual(status, "FAIL")
        self.assertTrue(any("Verified는 목록" in f for f in fails))
        self.assertTrue(any("Topic는 목록" in f for f in fails))
        bad = GOOD.replace("☑️ Not Started", "읽음")
        self.assertTrue(any("Verified 값이 규격 밖" in f for f in check_text(bad)[1]))

    def test_reading_status_is_required_everywhere(self):
        no_rs = GOOD.replace("Reading-Status:\n  - ☑️ Not Started\n", "")
        status, fails, _ = check_text(no_rs, "Public/AI/Concepts/x.md")
        self.assertEqual(status, "FAIL")
        self.assertTrue(any("필수 키 없음: Reading-Status" in f for f in fails))
        empty = GOOD.replace("Reading-Status:\n  - ☑️ Not Started\n", "Reading-Status:\n")
        self.assertTrue(any("Reading-Status 값이 비어 있음" in f for f in check_text(empty)[1]))

    def test_body_warnings(self):
        text = GOOD.replace("> [!summary]\n> 요약이다.", "# AdaGrad\n\n요약이다. ([1], [2])").replace(
            "## 관련 개념", "## 관련 노트")
        status, fails, warns = check_text(text)
        self.assertEqual((status, fails), ("WARN", []))
        joined = " | ".join(warns)
        for part in ("H1 제목", "summary", "옛 절 이름", "마지막 두 절", "인라인 출처 번호"):
            self.assertIn(part, joined)

    def test_math_and_wikilinks_are_not_citations(self):
        text = GOOD.replace("비유 하나.", "구간 $[0, 1]$과 `a[1]` 그리고 [[Adam]]을 본다.")
        self.assertEqual(check_text(text)[0], "PASS")

    def test_related_papers_section_may_sit_before_sources(self):
        text = GOOD.replace("## 출처", "## 관련 논문\n\n- [[Some Paper]]\n\n## 출처")
        self.assertEqual(check_text(text)[0], "PASS")

    def test_parse_frontmatter_lists(self):
        items, body = parse_frontmatter(GOOD)
        self.assertEqual(dict(items)["linked-bases"], ["[[Optimization.base]]"])
        self.assertTrue(body.lstrip().startswith("> [!summary]"))


if __name__ == "__main__":
    unittest.main()
