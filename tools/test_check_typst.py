#!/usr/bin/env python3
"""Тесты чистых функций линтера check_typst.py.

Запуск:  python3 -m unittest tools.test_check_typst  (из корня репозитория)
    или  python3 tools/test_check_typst.py
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_typst import (
    check_bib_count,
    check_bib_mentions,
    check_bib_order,
    check_dash,
    check_todo,
    parse_abbreviations,
    strip_comments,
)


class StripCommentsTest(unittest.TestCase):
    def test_removes_line_comment(self):
        self.assertEqual(strip_comments("текст // комментарий"), "текст ")

    def test_keeps_urls(self):
        self.assertEqual(strip_comments("см. https://typst.app/docs"), "см. https://typst.app/docs")

    def test_keeps_escaped_slashes(self):
        self.assertIn("\\//", strip_comments("Журнал \\// 2005. — № 5."))


class TodoTest(unittest.TestCase):
    def test_flags_todo_in_prose(self):
        findings = check_todo(Path("x.typ"), "строка с TODO внутри")
        self.assertEqual(len(findings), 1)

    def test_ignores_todo_in_comment(self):
        findings = check_todo(Path("x.typ"), "// TODO: дописать раздел")
        self.assertEqual(findings, [])


class DashTest(unittest.TestCase):
    def test_flags_hyphen_as_dash(self):
        findings = check_dash(Path("x.typ"), "знание - сила")
        self.assertEqual(len(findings), 1)

    def test_ignores_list_marker(self):
        findings = check_dash(Path("x.typ"), "- пункт списка;")
        self.assertEqual(findings, [])

    def test_ignores_code_spans(self):
        findings = check_dash(Path("x.typ"), "флаг `regen - check` в кавычках")
        self.assertEqual(findings, [])

    def test_ignores_arithmetic_in_nested_typst_expression(self):
        source = 'Для #(metrics.pairs.at("a").first - metrics.pairs.at("b").second) случаев.'
        self.assertEqual(check_dash(Path("x.typ"), source), [])


class AbbrevTest(unittest.TestCase):
    def test_parses_entries(self):
        text = "ИС — информационная система\n\nDSL — Domain-Specific Language\n"
        self.assertEqual(parse_abbreviations(text), ["ИС", "DSL"])


class BibOrderTest(unittest.TestCase):
    def test_detects_latin_before_cyrillic(self):
        findings = check_bib_order(["Fowler M. DSL.", "Брукс Ф. ММЧ."])
        self.assertTrue(any("вперемешку" in m for _, m in findings))

    def test_detects_disorder_inside_block(self):
        findings = check_bib_order(["Мартин Р.", "Брукс Ф."])
        self.assertTrue(any("нарушен порядок" in m for _, m in findings))

    def test_accepts_sorted(self):
        findings = check_bib_order(["Брукс Ф.", "Мартин Р.", "Fowler M."])
        self.assertEqual(findings, [])

    def test_diacritics_do_not_break_order(self):
        findings = check_bib_order(["Böhm C.", "Brooks F."])
        self.assertEqual(findings, [])


class BibMentionsTest(unittest.TestCase):
    def test_flags_unmentioned_cyrillic_author(self):
        findings = check_bib_mentions(["Гамма Э. Паттерны."], "текст без авторов")
        self.assertEqual(len(findings), 1)

    def test_skips_latin_entries(self):
        findings = check_bib_mentions(["Brooks F. P. No Silver Bullet."], "в тексте только Брукс")
        self.assertEqual(findings, [])


class BibCountTest(unittest.TestCase):
    def test_flags_stale_count(self):
        intro = "и списка литературы (74 наименования)."
        self.assertEqual(check_bib_count(intro, ["a", "b"])[0][0], "error")

    def test_accepts_matching_count(self):
        intro = "и списка литературы (2 наименования)."
        self.assertEqual(check_bib_count(intro, ["a", "b"]), [])

    def test_warns_when_count_missing(self):
        self.assertEqual(check_bib_count("без числа", ["a"])[0][0], "warn")

    def test_generated_counter_must_be_checked_against_real_entries(self):
        intro = "списка литературы (#metrics.stats.sources наименований)"
        self.assertEqual(check_bib_count(intro, ["a", "b"], generated_count=2), [])
        self.assertEqual(check_bib_count(intro, ["a", "b"], generated_count=3)[0][0], "error")
        self.assertEqual(check_bib_count(intro, ["a", "b"])[0][0], "error")


if __name__ == "__main__":
    unittest.main()
