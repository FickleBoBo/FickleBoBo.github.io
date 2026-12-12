"""render_report.py의 순수 검증 로직 테스트. 실행: python3 -m unittest discover -s .claude/skills/review-code/tests"""

import importlib.util
import os
import tempfile
import unittest

_SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "render_report.py")
_spec = importlib.util.spec_from_file_location("review_code_render", _SCRIPT)
rr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rr)

POST = """---
title: t
---

## 1. 아이디어

설명.

## 2. 코드

### 풀이 1: 기본 [Java]

```java
for (int i = 0; i < n; i++) {
    sum += a[i];
    sum += b[i];
}
```

### 풀이 2: 다른 방법 [C++]

```cpp
int x = 0;
```
"""


def solid(**kw):
    return {"kind": "정석 여부", "where": "풀이 1", "verdict": "정석", "text": "", **kw}


class FindingErrorTest(unittest.TestCase):
    def test_standard_verdict_needs_no_text(self):
        self.assertIsNone(rr.finding_error(solid()))

    def test_non_standard_needs_text(self):
        f = solid(verdict="비정석", grounding="제약 도출")
        self.assertIn("text", rr.finding_error(f))

    def test_non_standard_rejects_memory_only(self):
        f = solid(verdict="비정석", grounding="기억", text="더 일반적인 해")
        self.assertIn("불확실", rr.finding_error(f))

    def test_non_standard_without_grounding_rejected(self):
        f = solid(verdict="비정석", text="더 일반적인 해")
        self.assertIsNotNone(rr.finding_error(f))

    def test_non_standard_with_solid_grounding_ok(self):
        for grounding in rr.SOLID_GROUNDINGS:
            f = solid(verdict="비정석", grounding=grounding, text="더 일반적인 해")
            self.assertIsNone(rr.finding_error(f), grounding)

    def test_unknown_grounding_rejected(self):
        self.assertIsNotNone(rr.finding_error(solid(grounding="감")))

    def test_uncertain_may_cite_memory(self):
        f = solid(verdict="불확실", grounding="기억", text="에디토리얼을 모름")
        self.assertIsNone(rr.finding_error(f))

    def test_short_quote_rejected(self):
        f = {"kind": "불필요 요소", "where": "—", "text": "x", "quote": "for"}
        self.assertIn("4자", rr.finding_error(f))

    def test_quote_and_text_required(self):
        f = {"kind": "불필요 요소", "where": "—", "text": "x"}
        self.assertIsNotNone(rr.finding_error(f))

    def test_text_length_limit(self):
        f = solid(verdict="불확실", text="가" * (rr.MAX_TEXT_LENGTH + 1))
        self.assertIn("120", rr.finding_error(f))

    def test_where_format(self):
        self.assertIsNotNone(rr.finding_error(solid(where="풀이 1 · Rust")))
        self.assertIsNone(rr.finding_error(solid(where="풀이 1 · Java")))


class LocateTest(unittest.TestCase):
    def setUp(self):
        self.headings, self.code = rr.scan_code(POST)

    def test_headings_found(self):
        self.assertEqual(list(self.headings), ["풀이 1", "풀이 2"])

    def test_quote_found_only_in_scope(self):
        f = {"where": "풀이 2", "quote": "sum += a[i];"}
        self.assertEqual(rr.locate(f, self.headings, self.code), [])

    def test_ambiguous_quote_reports_count(self):
        f = {"where": "풀이 1 · Java", "quote": "sum += "}
        (place,) = rr.locate(f, self.headings, self.code)
        self.assertEqual(place[2], 2)

    def test_unique_quote_count_is_one(self):
        f = {"where": "풀이 1 · Java", "quote": "sum += b[i];"}
        (place,) = rr.locate(f, self.headings, self.code)
        self.assertEqual(place[2], 1)

    def test_without_quote_points_to_heading(self):
        f = {"where": "풀이 2", "quote": ""}
        label, number, _ = rr.locate(f, self.headings, self.code)[0]
        self.assertEqual((label, number), ("풀이 2", self.headings["풀이 2"]))


class EntryErrorsTest(unittest.TestCase):
    def entry(self, findings, post_text=POST):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(post_text)
        self.addCleanup(os.remove, path)
        return {"post": path, "source": "확인", "findings": findings}

    def test_requires_one_row_per_approach(self):
        errors = rr.entry_errors(self.entry([solid()]))
        self.assertTrue(any("접근마다" in e for e in errors))

    def test_complete_rows_pass(self):
        rows = [solid(), solid(where="풀이 2")]
        self.assertEqual(rr.entry_errors(self.entry(rows)), [])

    def test_missing_post_rejected(self):
        self.assertIsNotNone(rr.entry_errors({"post": "/없는/경로.md"}))


if __name__ == "__main__":
    unittest.main()
