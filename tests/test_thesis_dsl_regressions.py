"""Регрессии независимой проверки: ссылки, порядок, физические страницы."""

import json
import os
from pathlib import Path
import tempfile
import unittest

from bdd.inventory import source_items
from tools.thesis_dsl.generation import apply_outputs
from tools.thesis_dsl import layout as layout_api
from tools.thesis_dsl.layout import query_document
from tools.thesis_dsl.passport import PASSPORT
from tools.thesis_dsl.traces import load_trace_graph
from tools.thesis_dsl.__main__ import NUMERIC_SOURCES
from tools.thesis_dsl.rules_dsl import evaluate


ROOT = Path(__file__).resolve().parents[1]


class ReviewRegressions(unittest.TestCase):
    def test_projection_replaces_hardlink_without_changing_protected_inode(self):
        with tempfile.TemporaryDirectory() as directory:
            root, stage = Path(directory)/"repo", Path(directory)/"stage"
            (root/"generated").mkdir(parents=True)
            (stage/"generated").mkdir(parents=True)
            protected = root/"rules.py"
            protected.write_text("protected")
            os.link(protected, root/"generated/probe.txt")
            (stage/"generated/probe.txt").write_text("projection")
            apply_outputs(root, stage, ["generated/probe.txt"])
            self.assertEqual(protected.read_text(), "protected")
            self.assertEqual((root/"generated/probe.txt").read_text(), "projection")

    def test_trace_result_labels_do_not_depend_on_json_node_order(self):
        model = json.loads((ROOT/"specs/dissertation/model.json").read_text())
        model["nodes"].reverse()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"specs/dissertation").mkdir(parents=True)
            (root/"specs/dissertation/model.json").write_text(json.dumps(model))
            nodes = {node.id: node for node in load_trace_graph(root).nodes}
            self.assertEqual(nodes["result.model"].label, PASSPORT.novelty[0].text)

    def test_multiline_markup_eval_is_inventoried_but_ordinary_string_is_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root/"formula.typ"
            source.write_text('#let unused = "$z = 0$"\n#eval("$x = 1$",\n mode: "markup")')
            formulas = [item["expression"] for item in source_items(source, root) if item["kind"] == "math"]
            self.assertEqual(formulas, ["x = 1"])

    def test_page_counter_reset_cannot_hide_physical_page_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = '#set page(width: 100pt, height: 100pt)\n'
            source += "#pagebreak()\n".join(f"= Страница {index}\n" for index in range(1, 22))
            source += "#counter(page).update(1)\n"
            (root/"toy.typ").write_text(source)
            layout = query_document(root, "toy.typ")
            self.assertEqual(layout["pages"], 21)

    def test_show_rule_cannot_hide_changed_visible_passport(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            block = "Проанализировать процессы обмена знаниями."
            marked = '#metadata((thesis_dsl: "passport-boundary", block: "tasks", edge: "begin"))\n'
            marked += block + '\n\n#metadata((thesis_dsl: "passport", block: "tasks", text: '
            marked += json.dumps(block, ensure_ascii=False) + '))\n'
            (root/"toy.typ").write_text('#show "Проанализировать": "Не анализировать"\n' + marked)
            self.assertTrue(hasattr(layout_api, "visible_passport"), "Нет независимой проверки видимого текста")
            visible = layout_api.visible_passport(root, "toy.typ", {"tasks": block}, root/"check")
            self.assertFalse(visible["tasks"])
            (root/"toy.typ").write_text(marked)
            visible = layout_api.visible_passport(root, "toy.typ", {"tasks": block}, root/"positive")
            self.assertTrue(visible["tasks"])
            (root/"toy.typ").write_text(marked + '\n#block[\n#show "Проанализировать": "Не анализировать"\n' + marked + '\n]')
            visible = layout_api.visible_passport(root, "toy.typ", {"tasks": block}, root/"duplicate")
            self.assertFalse(visible["tasks"], "Неверная повторная копия скрылась за правильной первой")

    def test_manual_metrics_with_typst_nbsp_are_rejected_in_conclusion(self):
        context = {"texts": {"typst/parts/conclusion.typ": "Решено 99,9~%; медиана 999 лексем; p = 0.5."},
                   "numeric_sources": NUMERIC_SOURCES}
        violations = evaluate(context, selected=["numeric-literals"])
        self.assertEqual(len(violations), 3)

    def test_plural_manual_references_cannot_bypass_typed_links(self):
        for text in ("См. рисунки 1.3 и 1.4.", "На рисунках 1.3 и 1.4.", "В таблицах 3.1 и А.1."):
            with self.subTest(text=text):
                violations = evaluate({"texts": {"chapter.typ": text}}, selected=["typed-references"])
                self.assertTrue(violations)


if __name__ == "__main__":
    unittest.main()
