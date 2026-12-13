"""render_report.py의 순수 검증·등급 로직 테스트. 실행: python3 -m unittest discover -s .claude/skills/review-post/tests"""

import importlib.util
import os
import unittest

_SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "render_report.py")
_spec = importlib.util.spec_from_file_location("review_post_render", _SCRIPT)
rr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rr)

IDS = {"I1", "I2", "C1"}
STYLE = rr.style_text()


class GradeTest(unittest.TestCase):
    def test_clean_is_a(self):
        self.assertEqual(rr.grade(0, 0, 0), "A")

    def test_minor_or_one_two_notation_is_b(self):
        self.assertEqual(rr.grade(0, 1, 0), "B")
        self.assertEqual(rr.grade(0, 0, 1), "B")
        self.assertEqual(rr.grade(0, 0, 2), "B")

    def test_logic_or_three_notation_kinds_is_c(self):
        self.assertEqual(rr.grade(1, 0, 0), "C")
        self.assertEqual(rr.grade(0, 0, 3), "C")


class SeverityTest(unittest.TestCase):
    def test_fixed_by_category(self):
        self.assertEqual(rr.severity({"category": "표기"}), "표기")
        self.assertEqual(rr.severity({"category": "맞춤법"}), "표기")
        self.assertEqual(rr.severity({"category": "구조"}), "경미")

    def test_reported_for_code_and_constraint(self):
        f = {"category": "코드-설명", "severity": "로직"}
        self.assertEqual(rr.severity(f), "로직")


class FindingErrorTest(unittest.TestCase):
    def finding(self, **kw):
        return {
            "category": "표기",
            "unit": "I1",
            "basis": "→ 고침",
            "rule": "의존명사",
            **kw,
        }

    def test_valid_notation(self):
        self.assertIsNone(rr.finding_error(self.finding(), IDS, STYLE))

    def test_invented_rule_rejected(self):
        f = self.finding(rule="내가 지어낸 규칙 이름 xyz")
        self.assertIn("STYLE.md", rr.finding_error(f, IDS, STYLE))

    def test_too_short_rule_rejected(self):
        self.assertIsNotNone(rr.finding_error(self.finding(rule="가"), IDS, STYLE))

    def test_rule_not_checked_without_style(self):
        f = self.finding(rule="아무 이름")
        self.assertIsNone(rr.finding_error(f, IDS))

    def test_unknown_unit(self):
        self.assertIn("단위", rr.finding_error(self.finding(unit="I9"), IDS, STYLE))

    def test_code_finding_needs_severity(self):
        f = {"category": "코드-설명", "unit": "I1", "basis": "코드 3째 줄"}
        self.assertIsNotNone(rr.finding_error(f, IDS, STYLE))
        self.assertIsNone(rr.finding_error({**f, "severity": "경미"}, IDS, STYLE))

    def test_notation_needs_rule(self):
        f = {"category": "맞춤법", "unit": "C1", "basis": "→ x"}
        self.assertIsNotNone(rr.finding_error(f, IDS, STYLE))

    def test_empty_basis_rejected(self):
        self.assertIsNotNone(rr.finding_error(self.finding(basis=" "), IDS, STYLE))


class UnitsErrorTest(unittest.TestCase):
    UNITS = (("I1", "idea", "a"), ("C1", "code", "b"))

    def test_complete(self):
        self.assertIsNone(rr.units_error({"I1": "맥락", "C1": "함정"}, self.UNITS))

    def test_missing_extra_and_bad_role(self):
        msg = rr.units_error({"I1": "엉뚱", "I7": "맥락"}, self.UNITS)
        self.assertIn("빠진 단위: C1", msg)
        self.assertIn("없는 단위: I7", msg)
        self.assertIn("역할 오류", msg)


class DiagramErrorTest(unittest.TestCase):
    def test_reason_string(self):
        self.assertIsNone(rr.diagram_error("해당 없음: 상태 변화 없음", IDS))

    def test_candidate_limit_and_shape(self):
        c = {"unit": "I1", "show": "큐", "format": "단계 넘기기", "input": "3"}
        self.assertIsNone(rr.diagram_error([c], IDS))
        self.assertIsNotNone(rr.diagram_error([c, c, c], IDS))
        self.assertIsNotNone(rr.diagram_error([{**c, "unit": "I9"}], IDS))
        self.assertIsNotNone(rr.diagram_error([], IDS))


if __name__ == "__main__":
    unittest.main()
