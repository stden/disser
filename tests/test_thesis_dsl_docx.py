"""DOCX сохраняет значения DSL и отклоняет неподдержанные вычисления."""

import importlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


class DocxProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docx = importlib.import_module("tools.thesis_dsl.docx")
        cls.context = cls.docx.projection_context(ROOT)

    def project(self, source):
        return self.docx.project_text(source, self.context)

    def test_metrics_round_like_typst_and_preserve_small_probability(self):
        self.assertEqual(self.project('#metric("series2.by_condition.K_C_dsl.rate_pct", digits: 0)'), "98")
        self.assertEqual(self.project('#metric("compactness.conditions.K_C_dsl.original_median", digits: 1)'), "385,5")
        probability = self.project('#p-value("series2.pairs.K_C_dsl vs K_A_none.p_mcnemar")')
        self.assertIn("10^", probability)
        self.assertNotIn("0,000", probability)

    def test_computed_counts_differences_and_nested_pair_keys(self):
        text = self.project('''#metrics.series2.by_task.len()
#(updated-rule.threshold + 1)
#(metrics.sensitivity.by_condition.K_B_glossary.pass - metrics.series2.by_condition.K_B_glossary.pass)
#(metrics.series2.pairs.at("K_C_dsl vs K_B_glossary").only_first + metrics.series2.pairs.at("K_C_dsl vs K_B_glossary").only_second)
#calc.min(..dsl-task-results.map(result => result.first()))
#dsl-task-results.first().last()''')
        self.assertEqual(text.splitlines(), ["10", "12001", "5", "8", "3", "4"])

    def test_loyalty_raw_example_and_education_are_projected(self):
        raw = '#raw("начислять если сумма > " + str(base-rule.threshold) + " ставка " + str(base-rule.high_rate) + " иначе " + str(base-rule.base_rate) + ";", lang: "text", block: true)'
        self.assertIn("начислять если сумма > 10000 ставка 200 иначе 100;", self.project(raw))
        self.assertEqual(self.project('#education-metric("shen_sample_size")'), "52")
        self.assertIn("Формализовать понятия", self.project("#education-competency-table()"))

    def test_citations_use_registry_numbers_and_unknown_ids_fail(self):
        entries = importlib.import_module("tools.thesis_dsl.citations").BIBLIOGRAPHY
        first, last = entries[0], entries[-1]
        self.assertEqual(self.project(f'#source-cite("{last.source_id}", "{first.source_id}")'), f"[{first.number}, {last.number}]")
        with self.assertRaisesRegex(ValueError, "bib:missing"):
            self.project('#source-cite("bib:missing")')
        self.assertEqual(self.project(f'https://example.com/page#section #source-anchor("{first.source_id}")'),
                         'https://example.com/page#section ')

    def test_unknown_helper_and_arbitrary_code_fail_without_side_effects(self):
        with self.assertRaisesRegex(ValueError, "unknown-helper"):
            self.project('#unknown-helper("value")')
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)/"forbidden"
            with self.assertRaises(ValueError):
                self.project(f'#(__import__("pathlib").Path("{target}").touch())')
            self.assertFalse(target.exists())

    def test_raw_examples_are_preserved_and_metadata_is_removed(self):
        raw = '```text\n#unknown-helper("example")\n```'
        self.assertEqual(self.project(raw), raw)
        self.assertEqual(self.project('text\n#metadata((thesis_dsl: "passport", text: "copy"))'), "text\n")

    def test_root_includes_preserve_tree_and_cycles_fail(self):
        preprocessing = importlib.import_module("tools.pandoc_preprocess")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/"typst/parts").mkdir(parents=True)
            (root/"generated").mkdir()
            (root/"generated/passport.typ").write_text("canonical")
            entry = root/"typst/parts/chapter.typ"
            entry.write_text('#include "/generated/passport.typ"')
            self.assertEqual(preprocessing.segments(entry, root=root), [(root/"generated", "canonical")])
            (root/"generated/passport.typ").write_text('#include "/typst/parts/chapter.typ"')
            with self.assertRaisesRegex(ValueError, "Цикл"):
                preprocessing.segments(entry, root=root)

    def test_chunks_preserve_whole_tables_math_and_raw_examples(self):
        preprocessing = importlib.import_module("tools.pandoc_preprocess")
        source = 'paragraph\n\n#figure(table([one],\n\n[two]))\n\n$ x +\n\n y $\n\n```text\na\n\nb\n```'
        chunks = list(preprocessing.document_chunks(source))
        self.assertEqual(len(chunks), 4)
        self.assertIn('[one],\n\n[two]', chunks[1])
        self.assertIn('$ x +\n\n y $', chunks[2])
        self.assertIn('a\n\nb', chunks[3])

    def test_inline_generated_table_is_static_and_pandoc_readable(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, stage = Path(temporary)/"repo", Path(temporary)/"stage"
            (root/"typst/parts").mkdir(parents=True)
            (root/"generated").mkdir()
            original = '#figure({ include "../../generated/taxonomy.typ" }, caption: [Классификация])'
            chapter = root/"typst/parts/chapter.typ"
            chapter.write_text(original)
            (root/"generated/taxonomy.typ").write_text('#set text(size: 10pt)\n#table(columns: 1, [Проверяемая ячейка])')
            with patch.object(self.docx, "projection_context", return_value=dict(self.context)):
                self.docx.prepare_tree(root, stage)
            self.assertEqual(chapter.read_text(), original)
            projected = (stage/"typst/parts/chapter.typ").read_text()
            result = subprocess.run(["pandoc", "-f", "typst", "-t", "plain"], input=projected,
                                    capture_output=True, text=True, timeout=10, check=True)
            self.assertIn("Проверяемая ячейка", result.stdout)

    def test_unknown_generated_include_fails_before_pandoc(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, stage = Path(temporary)/"repo", Path(temporary)/"stage"
            (root/"typst/parts").mkdir(parents=True)
            (root/"generated").mkdir()
            (root/"typst/parts/chapter.typ").write_text('#include "/generated/unsupported.typ"')
            (root/"generated/unsupported.typ").write_text('#unknown-helper()')
            with patch.object(self.docx, "projection_context", return_value=dict(self.context)):
                with self.assertRaisesRegex(ValueError, "Неизвестная проекция"):
                    self.docx.prepare_tree(root, stage)

    def test_real_docx_contains_projected_values_text_and_raster_image(self):
        preprocessing = importlib.import_module("tools.pandoc_preprocess")
        with tempfile.TemporaryDirectory() as temporary:
            root, stage = Path(temporary)/"repo", Path(temporary)/"stage"
            (root/"typst/parts").mkdir(parents=True)
            (root/"generated/passport").mkdir(parents=True)
            (root/"generated/figures").mkdir()
            (root/"generated/passport/tasks.typ").write_text("Каноническая задача")
            (root/"generated/figures/example.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><rect x="3" y="3" width="14" height="14" fill="black"/></svg>')
            chapter = root/"typst/parts/chapter.typ"
            chapter.write_text('''#metric("compactness.conditions.K_C_dsl.original_median", digits: 1)
#include "/generated/passport/tasks.typ"
#figure(image("/generated/figures/example.svg"), caption: [Пример])''')
            with patch.object(self.docx, "projection_context", return_value=dict(self.context)):
                self.docx.prepare_tree(root, stage)
            output = Path(temporary)/"example.docx"
            preprocessing.build_docx(stage/"typst/parts/chapter.typ", output, stage/"typst/figures", root=stage)
            with ZipFile(output) as archive:
                document = ET.fromstring(archive.read("word/document.xml"))
                text = "".join(item.text or "" for item in document.iter() if item.tag.rsplit("}", 1)[-1] == "t")
                self.assertIn("385,5", text)
                self.assertIn("Каноническая задача", text)
                self.assertTrue(any(name.startswith("word/media/") and name.endswith(".png") for name in archive.namelist()))
            self.assertFalse((root/"generated/figures/example.png").exists())

    def test_compiler_reference_numbers_follow_target_context_and_appendix_reset(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            (root/"example.typ").write_text('''#set heading(numbering: "1")
#show heading.where(level: 1): it => { counter(figure.where(kind: table)).update(0); it }
#set figure(numbering: n => {
  let h = query(heading.where(level: 1).before(here())).last()
  if h.numbering == none { "А." + str(n) } else { numbering("1.1", counter(heading).get().first(), n) }
})
= Глава
#figure(table(columns: 1, [Первая]), kind: table, supplement: [Таблица]) <tab:first>
#heading(level: 1, numbering: none)[Приложение]
#figure(table(columns: 1, [Приложение]), kind: table, supplement: [Таблица]) <tab:portfolio-practices>
''')
            references=self.docx.compiler_references(root,"example.typ")
            self.assertEqual(references["tab:first"]["number"], "1.1")
            self.assertEqual(references["tab:portfolio-practices"]["number"], "А.1")
            self.assertIn("Таблица", references["tab:portfolio-practices"]["default"])

    def test_reference_words_use_compiler_numbers_and_raw_examples_stay_literal(self):
        context=dict(self.context, references={"tab:portfolio-practices":{"number":"А.1","default":"Таблица А.1"}})
        source='См. @tab:portfolio-practices[таблицу]; @tab:portfolio-practices. `@tab:portfolio-practices`'
        projected=self.docx.project_text(source,context)
        self.assertEqual(projected,'См. таблицу~А.1; Таблица А.1. `@tab:portfolio-practices`')
        with self.assertRaisesRegex(ValueError,"tab:missing"):
            self.docx.project_text('@tab:missing',context)
        caption=self.docx.project_text('#figure(table([cell]), caption: [Портфель]) <tab:portfolio-practices>',context)
        self.assertIn('caption: [Таблица А.1. Портфель]',caption)


if __name__ == "__main__":
    unittest.main()
