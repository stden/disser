"""Независимые положительные и отрицательные контракты контура генерации."""

import hashlib
import importlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def api(module_name, *names):
    module = importlib.import_module(f"tools.thesis_dsl.{module_name}")
    for name in names:
        assert hasattr(module, name), f"Отсутствует API {module_name}.{name}"
    return module


class ProjectionTests(unittest.TestCase):
    def test_flat_metrics_preserve_pair_labels_and_small_p(self):
        generation = api("generation", "flatten_metrics")
        data = {"series": {"rate": 0.225, "ci": [0.1, 0.4],
                           "pairs": {"C vs B": {"p_mcnemar": 2**-30}}}}
        flat = generation.flatten_metrics(data)
        self.assertEqual(flat["series.rate_pct"], 22.5)
        self.assertEqual(flat["series.ci_pct.1"], 40)
        self.assertEqual(flat["series.pairs.C vs B.p_mcnemar"], 2**-30)

    def test_projection_is_deterministic_and_has_exact_passport(self):
        generation = api("generation", "generate_outputs")
        with tempfile.TemporaryDirectory() as temporary:
            first, second = Path(temporary)/"first", Path(temporary)/"second"
            one = generation.generate_outputs(ROOT, first, figures=False, slides=False)
            two = generation.generate_outputs(ROOT, second, figures=False, slides=False)
            self.assertEqual(set(one), set(two))
            self.assertTrue(one)
            for path in one:
                self.assertEqual((first/path).read_bytes(), (second/path).read_bytes(), path)
            self.assertIn("typst/metadata.typ", one)
            self.assertIn("generated/education.typ", one)
            self.assertIn("generated/metrics.typ", one)
            expected = "Проанализировать процессы обмена знаниями между экспертом и программистом"
            self.assertIn(expected, (first/"generated/passport/goal-tasks.typ").read_text())
            values = json.loads((first/"generated/metric-values.json").read_text())
            self.assertEqual(values["series2.by_condition.K_C_dsl.rate_pct"], 97.5)
            self.assertEqual(values["compactness.conditions.K_C_dsl.compact_median"], 84)
            self.assertIn("[10000], [100], [200]", (first/"generated/loyalty.typ").read_text())
            self.assertIn("<tab:education-competencies>", (first/"generated/education.typ").read_text())

    def test_unmanaged_path_and_path_traversal_are_rejected(self):
        generation = api("generation", "apply_outputs")
        with tempfile.TemporaryDirectory() as temporary:
            root, stage = Path(temporary)/"repo", Path(temporary)/"stage"
            root.mkdir()
            stage.mkdir()
            for path in ("CLAUDE.md", "generated/../../outside"):
                with self.assertRaises(ValueError):
                    generation.apply_outputs(root, stage, [path])

    def test_symlink_cannot_redirect_projection_to_a_protected_file(self):
        generation = api("generation", "apply_outputs")
        with tempfile.TemporaryDirectory() as temporary:
            root, stage = Path(temporary)/"repo", Path(temporary)/"stage"
            (root/"generated").mkdir(parents=True)
            (stage/"generated").mkdir(parents=True)
            (root/"protected.py").write_bytes(b"trusted")
            (root/"generated/link.txt").symlink_to(root/"protected.py")
            (stage/"generated/link.txt").write_bytes(b"rewrite")
            with self.assertRaises(ValueError):
                generation.apply_outputs(root, stage, ["generated/link.txt"])
            self.assertEqual((root/"protected.py").read_bytes(), b"trusted")

    def test_generated_typst_helpers_compile_with_real_small_p_and_table(self):
        generation = api("generation", "generate_outputs")
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary)
            generation.generate_outputs(ROOT, stage, figures=False, slides=False)
            (stage/"probe.typ").write_text('''#import "generated/metrics.typ": metric, p-value
#import "generated/education.typ": education-metric, education-competency-table
#metric("series2.by_condition.K_C_dsl.rate_pct", digits: 1)
#p-value("series2.pairs.K_C_dsl vs K_A_none.p_mcnemar")
#education-metric("shen_sample_size")
#education-competency-table()
''')
            result = subprocess.run(["typst", "compile", "--root", str(stage),
                                     str(stage/"probe.typ"), str(stage/"probe.pdf")], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = subprocess.run(["pdftotext", str(stage/"probe.pdf"), "-"], capture_output=True, text=True, check=True).stdout
            self.assertIn("97,5", text)
            self.assertIn("52", text)
            self.assertNotIn("0,000", text)


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.rules = api("rules_dsl", "Violation", "rule", "evaluate", "REGISTRY")

    def check(self, identifier, context):
        return self.rules.evaluate(context, selected=[identifier])

    def test_registry_duplicate_ids_and_exact_journal(self):
        identifier = "test.registry.exact"
        @self.rules.rule(identifier)
        def example_rule(context):
            return [self.rules.Violation(identifier, "one.typ", "Ошибка", "E1")]
        try:
            with self.assertRaises(ValueError):
                self.rules.rule(identifier)(example_rule)
            actual = self.check(identifier, {})
            self.assertEqual(actual, (self.rules.Violation(identifier, "one.typ", "Ошибка", "E1"),))
        finally:
            self.rules.REGISTRY.pop(identifier)

    def test_drift_reports_only_different_or_missing_files_without_writing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/"same").write_bytes(b"same")
            (root/"changed").write_bytes(b"old")
            expected = {"same": b"same", "changed": b"new", "missing": b"value"}
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            log = self.check("projection-drift", {"root": root, "expected": expected})
            self.assertEqual({v.source for v in log}, {"changed", "missing"})
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_tone_and_numeric_literals_have_source_evidence(self):
        context = {"texts": {"chapter.typ": "При данной сверке результат 97,5 %; $p = 0.008$."},
                   "numeric_sources": {"chapter.typ"}}
        tone = self.check("author-tone", context)
        numeric = self.check("numeric-literals", context)
        self.assertEqual(len(tone), 1)
        self.assertEqual(len(numeric), 2)
        self.assertTrue(all(v.source == "chapter.typ" and v.evidence for v in (*tone, *numeric)))

    def test_layout_percentages_are_not_experiment_percentages(self):
        context = {"texts": {"chapter.typ": '#image("plot.svg", width: 100%, height: 90%)\nРешено 97,5 %.'},
                   "numeric_sources": {"chapter.typ"}}
        self.assertEqual(len(self.check("numeric-literals", context)), 1)

    def test_manual_medians_and_lexeme_counts_are_rejected(self):
        context = {"texts": {"chapter.typ": "Медиана 385,5; компактная форма — 84 лексемы."},
                   "numeric_sources": {"chapter.typ"}}
        self.assertEqual(len(self.check("numeric-literals", context)), 2)

    def test_typed_refs_reject_manual_numbers_and_broken_targets(self):
        context = {"texts": {"chapter.typ": "см. таблицу 3.1; @tab:valid"},
                   "layouts": {"dissertation": {"figures": [{"label": "<tab:valid>", "kind": "table"}],
                                               "refs": [{"target": "<tab:missing>"}]}}}
        log = self.check("typed-references", context)
        self.assertEqual(len(log), 2)
        self.assertTrue(any("3.1" in v.evidence for v in log))
        self.assertTrue(any("tab:missing" in v.evidence for v in log))

    def test_table_label_cannot_silently_refer_to_an_image(self):
        self.assertEqual(len(self.check("typed-references", {"layouts": {"toy": {
            "figures": [{"label": "<tab:wrong>", "kind": "image"}],
            "refs": [{"target": "<tab:wrong>"}]}}})), 1)

    def test_layout_coverage_and_abstract_page_limit(self):
        layouts = {"abstract": {"pages": 21, "figures": [
            {"label": "<fig:unreferenced>", "kind": "image"}], "refs": []}}
        self.assertEqual(len(self.check("layout-coverage", {"layouts": layouts})), 2)

    def test_document_counters_are_checked_against_compiled_state(self):
        self.assertIn("document-counters", self.rules.REGISTRY)
        context = {"document_stats": {"pages": 10, "figures": 2, "tables": 0},
                   "layouts": {"dissertation": {"pages": 11, "figures": [
                       {"kind": "image"}, {"kind": "table"}]}}}
        self.assertEqual(len(self.check("document-counters", context)), 3)

    def test_semantic_statuses_do_not_turn_plans_into_observations(self):
        nodes = [{"id": "future", "status": "план", "execution": "completed"},
                 {"id": "honest", "status": "план", "execution": "not_run"}]
        log = self.check("scientific-status", {"model_nodes": nodes})
        self.assertEqual(len(log), 1)
        self.assertIn("future", log[0].evidence)

    def test_geometry_bounds_must_leave_real_padding(self):
        geometry = {"items": [{"name": "cropped", "width": 100, "height": 80,
                                "padding": 10, "bounds": [0, 10, 95, 70]}]}
        log = self.check("figure-geometry", {"geometry": [geometry]})
        self.assertEqual(len(log), 1)
        self.assertIn("cropped", log[0].evidence)

    def test_protected_rule_hash_is_not_accepted_from_current_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root/"tools/thesis_dsl/rules_dsl.py"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"modified")
            manifest = {"protected": {"tools/thesis_dsl/rules_dsl.py": hashlib.sha256(b"original").hexdigest()}}
            self.assertEqual(len(self.check("protected-rules", {"root": root, "manifest": manifest})), 1)

    def test_passport_metadata_compares_exact_characters(self):
        context = {"passport_blocks": {"tasks": "точный текст"}, "layouts": {"dissertation": {
            "metadata": [{"thesis_dsl": "passport", "block": "tasks", "text": "точный текст!"}]}}}
        self.assertEqual(len(self.check("passport-identity", context)), 1)

    def test_png_heuristic_and_svg_viewport_are_independent_checks(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            png = root/"good.png"
            subprocess.run(["convert", "-size", "20x20", "xc:white", "-fill", "black", "-draw",
                            "rectangle 4,4 15,15", str(png)], check=True)
            self.assertEqual(self.rules.png_padding(png), 4)
            (root/"bad.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 19 20"/>')
            report = {"_directory": str(root), "figures": [{"name": "bad", "width": 20, "height": 20,
                "padding": 2, "bounds": [4, 4, 16, 16], "svg": "bad.svg", "png": "good.png"}]}
            log = self.check("figure-geometry", {"geometry": [report]})
            self.assertEqual(len(log), 1)
            self.assertIn("viewBox", log[0].message)


class ReadOnlyCliTests(unittest.TestCase):
    def test_check_uses_a_sandbox_and_keeps_every_active_file_unchanged(self):
        engine = api("__main__", "run")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/"generated").mkdir()
            (root/"tools/thesis_dsl").mkdir(parents=True)
            rules_file = root/"tools/thesis_dsl/rules_dsl.py"
            rules_file.write_bytes(b"trusted")
            (root/"specs/dissertation").mkdir(parents=True)
            (root/"specs/dissertation/model.json").write_text('{"nodes": []}')
            (root/"generated/probe.txt").write_bytes(b"old")
            manifest = {"files": {}, "protected": {"tools/thesis_dsl/rules_dsl.py": hashlib.sha256(b"trusted").hexdigest()}}
            (root/"generated/manifest-slides.json").write_text(json.dumps(manifest))
            before = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            def generate(repo, stage, **options):
                self.assertNotEqual(repo, stage)
                (stage/"generated").mkdir(parents=True)
                (stage/"generated/probe.txt").write_bytes(b"new")
                return ("generated/probe.txt",)
            with patch.object(engine, "generate_outputs", generate), patch.object(engine, "apply_outputs") as apply:
                with patch.object(engine, "_document_context", return_value=({}, [])):
                    result = engine.run(root, "slides", apply=False)
            apply.assert_not_called()
            self.assertEqual(result["violation_count"], 2)
            after = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(before, after)


class LayoutTests(unittest.TestCase):
    def test_typst_introspection_gets_elements_labels_refs_and_final_pages(self):
        layout = api("layout", "query_document")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/"toy.typ").write_text('''#set page(width: 100mm, height: 100mm)
= Заголовок
Ссылка @fig:one.
#figure(rect(width: 20mm, height: 10mm), kind: image, caption: [Пример]) <fig:one>
#metadata((thesis_dsl: "passport", block: "tasks", text: "точно"))
''')
            result = layout.query_document(root, "toy.typ")
            self.assertEqual(result["pages"], 1)
            self.assertEqual(result["headings"][0]["body"]["text"], "Заголовок")
            self.assertEqual(result["figures"][0]["label"], "<fig:one>")
            self.assertEqual(result["refs"][0]["target"], "<fig:one>")
            self.assertIn({"thesis_dsl": "passport", "block": "tasks", "text": "точно"}, result["metadata"])


if __name__ == "__main__":
    unittest.main()
