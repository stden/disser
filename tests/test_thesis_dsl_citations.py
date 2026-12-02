"""Регрессии проверяемых библиографических привязок."""

from dataclasses import FrozenInstanceError
import importlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


def citation_api():
    try:
        return importlib.import_module("tools.thesis_dsl.citations")
    except ModuleNotFoundError:
        return None


class CitationBindingTests(unittest.TestCase):
    def setUp(self):
        self.api = citation_api()
        self.assertIsNotNone(self.api, "Отсутствует типизированный реестр библиографии")
        self.entries = (self.api.BibliographicEntry("bib:alpha", 1, "Alpha. Work. 2020."),)
        self.binding = self.api.Binding("bib:alpha", "chapter.typ", "Именно эта работа", "Названы работа и результат", "high")
        self.texts = {"chapter.typ": "Именно эта работа определяет метод."}

    def test_edit_plan_groups_sources_at_one_anchor_without_writing(self):
        entries = (*self.entries, self.api.BibliographicEntry("bib:beta", 2, "Beta. Work. 2021."))
        second = self.api.Binding("bib:beta", "chapter.typ", self.binding.anchor, "Вторая работа", "high")
        before = dict(self.texts)
        edits = self.api.plan_citation_edits(entries, (second, self.binding), self.texts)
        self.assertEqual(edits["chapter.typ"], 'Именно эта работа #source-cite("bib:alpha", "bib:beta") определяет метод.')
        self.assertEqual(self.texts, before)

    def test_invalid_plan_fails_before_returning_modified_text(self):
        with self.assertRaisesRegex(ValueError, "anchor"):
            self.api.plan_citation_edits(self.entries, (self.binding,), {"chapter.typ": "Другой текст"})

    def test_compiled_metadata_is_required_for_coverage(self):
        metadata = ({"thesis_dsl": "bibliography-entry", "source_id": "bib:alpha", "number": 1},
                    {"thesis_dsl": "citation", "ids": ["bib:alpha"]})
        self.assertEqual(self.api.validate_citation_metadata(self.entries, metadata), ())
        errors = self.api.validate_citation_metadata(self.entries, ())
        self.assertTrue(any("uncited-source" in error for error in errors))

    def test_compiled_unknown_id_and_missing_anchor_are_rejected(self):
        metadata = ({"thesis_dsl": "citation", "ids": ["bib:alpha", "bib:unknown"]},)
        errors = self.api.validate_citation_metadata(self.entries, metadata)
        self.assertTrue(any("unknown-source" in error for error in errors))
        self.assertTrue(any("missing-bibliography-anchor" in error for error in errors))

    def test_compiled_duplicate_anchor_and_wrong_number_are_rejected(self):
        anchor = {"thesis_dsl": "bibliography-entry", "source_id": "bib:alpha", "number": 2}
        errors = self.api.validate_citation_metadata(self.entries, (anchor, anchor))
        self.assertTrue(any("duplicate-label" in error for error in errors))
        self.assertTrue(any("wrong-number" in error for error in errors))

    def test_duplicate_and_noncontiguous_registry_numbers_are_rejected(self):
        for number in (1, 3):
            with self.subTest(number=number):
                entries = (*self.entries, self.api.BibliographicEntry("bib:beta", number, "Beta."))
                errors = self.api.validate_bindings(entries, (), {})
                self.assertTrue(any("registry-number" in error for error in errors))

    def test_generated_helper_renders_real_numbers_and_compiled_metadata(self):
        entries = (*self.entries, self.api.BibliographicEntry("bib:beta", 2, "Beta. Work. 2021."))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "generated").mkdir()
            (root / "typst/parts").mkdir(parents=True)
            (root / "generated/citations.typ").write_text(self.api.render_citation_helpers(entries))
            (root / "typst/parts/bibliography.typ").write_text(self.api.render_bibliography(entries))
            (root / "toy.typ").write_text('#import "generated/citations.typ": source-cite\nReferences #source-cite("bib:alpha") and #source-cite("bib:beta").\n#include "typst/parts/bibliography.typ"\n')
            subprocess.run(["typst", "compile", "--root", str(root), str(root / "toy.typ"), str(root / "toy.pdf")], check=True, capture_output=True, text=True)
            pdf = subprocess.run(["pdftotext", str(root / "toy.pdf"), "-"], check=True, capture_output=True, text=True).stdout
            self.assertIn("References [1] and [2].", pdf)
            self.assertIn("1. Alpha.", pdf)
            self.assertIn("2. Beta.", pdf)
            query = subprocess.run(["typst", "eval", "--root", str(root), "--in", str(root / "toy.typ"), "query(metadata).map(e => e.value)"], check=True, capture_output=True, text=True)
            self.assertEqual(self.api.validate_citation_metadata(entries, json.loads(query.stdout)), ())

    def test_active_catalogue_excludes_archived_unused_sources(self):
        entries = self.api.BIBLIOGRAPHY
        self.assertGreater(len(entries), 200)
        self.assertEqual([entry.number for entry in entries], list(range(1, len(entries) + 1)))
        self.assertFalse(any("WyCash" in entry.bib_entry for entry in entries))
        for retained in ("QReal", "Tatarnikov", "Widening Gap", "Bridging Novice", "Libkin"):
            self.assertTrue(any(retained in entry.bib_entry for entry in entries), retained)

    def test_migration_plan_includes_imports_and_generated_files_without_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "typst/parts/chapter.typ"
            source.parent.mkdir(parents=True)
            source.write_text(self.texts["chapter.typ"])
            binding = self.api.Binding("bib:alpha", "typst/parts/chapter.typ", self.binding.anchor, "Работа названа", "high")
            outputs = self.api.plan_citation_files(root, (binding,), self.entries)
            self.assertTrue(outputs["typst/parts/chapter.typ"].startswith('#import "../../generated/citations.typ": source-cite'))
            self.assertIn("typst/parts/bibliography.typ", outputs)
            self.assertIn("generated/citations.typ", outputs)
            self.assertEqual(source.read_text(), self.texts["chapter.typ"])
            self.assertFalse((root / "generated").exists())

    def test_migration_preserves_required_heading_as_first_line(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "chapter.typ"
            source.write_text("== Глава\nИменно эта работа определяет метод.")
            outputs = self.api.plan_citation_files(root, (self.binding,), self.entries)
            self.assertEqual(outputs["chapter.typ"].splitlines()[0], "== Глава")
            self.assertIn('#import "generated/citations.typ": source-cite', outputs["chapter.typ"])

    def test_shared_intro_does_not_require_bibliography_in_abstract(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "citations.typ").write_text(self.api.render_citation_helpers(self.entries))
            (root / "abstract.typ").write_text('#import "citations.typ": source-cite\nAbstract sentence. #source-cite("bib:alpha")\n')
            compiled = subprocess.run(["typst", "compile", str(root / "abstract.typ"), str(root / "abstract.pdf")], capture_output=True, text=True)
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            pdf = subprocess.run(["pdftotext", str(root / "abstract.pdf"), "-"], check=True, capture_output=True, text=True).stdout
            self.assertIn("Abstract sentence.", pdf)
            self.assertNotIn("[1]", pdf)

    def test_entries_are_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            self.entries[0].number = 2

    def test_valid_binding_has_no_errors(self):
        self.assertEqual(self.api.validate_bindings(self.entries, (self.binding,), self.texts), ())

    def test_unknown_source_is_rejected(self):
        binding = self.api.Binding("bib:missing", "chapter.typ", "Именно эта работа", "Проверка", "high")
        errors = self.api.validate_bindings(self.entries, (binding,), self.texts)
        self.assertTrue(any("unknown-source" in error and "bib:missing" in error for error in errors))

    def test_absent_and_ambiguous_anchors_are_rejected(self):
        for text in ("Иной фрагмент", "Именно эта работа. Именно эта работа."):
            with self.subTest(text=text):
                errors = self.api.validate_bindings(self.entries, (self.binding,), {"chapter.typ": text})
                self.assertTrue(any("anchor" in error and "chapter.typ" in error for error in errors))

    def test_duplicate_labels_are_rejected(self):
        duplicate = self.api.BibliographicEntry("bib:alpha", 2, "Another work.")
        errors = self.api.validate_bindings((*self.entries, duplicate), (), self.texts)
        self.assertTrue(any("duplicate-label" in error for error in errors))

    def test_missing_source_file_is_reported(self):
        errors = self.api.validate_bindings(self.entries, (self.binding,), {})
        self.assertTrue(any("missing-file" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
