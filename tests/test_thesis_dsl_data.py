"""Проверки точных данных, независимых границ и исторического происхождения."""

import hashlib
import importlib
import json
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError, is_dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def required_module(name, *symbols):
    module = importlib.import_module(f"tools.thesis_dsl.{name}")
    for symbol in symbols:
        assert hasattr(module, symbol), f"Отсутствует DSL API: {name}.{symbol}"
    return module


class PassportDataTests(unittest.TestCase):
    def setUp(self):
        self.module = required_module("passport", "PASSPORT", "METADATA")

    def test_frozen_dataclasses_and_cardinality(self):
        passport = self.module.PASSPORT
        self.assertTrue(is_dataclass(passport))
        self.assertEqual((len(passport.tasks), len(passport.novelty), len(passport.positions)), (5, 4, 4))
        for item in (passport.goal, *passport.tasks, *passport.novelty, *passport.positions):
            self.assertTrue(is_dataclass(item))
            self.assertTrue(item.text)
            self.assertTrue(item.source.startswith("typst/parts/intro/"))
            with self.assertRaises(FrozenInstanceError):
                item.text = "изменение"
        with self.assertRaises(FrozenInstanceError):
            passport.goal = None

    def test_passport_preserves_every_approved_character(self):
        passport = self.module.PASSPORT
        blocks = {
            "goal-tasks": passport.goal_prefix + passport.goal.text + passport.goal_suffix
                + "\n\n" + "".join("+ " + item.text + "\n" for item in passport.tasks),
            "novelty": passport.novelty_heading + "\n"
                + "".join("+ " + item.text + "\n" for item in passport.novelty),
            "positions": passport.positions_heading + "\n"
                + "".join("+ " + item.text + "\n" for item in passport.positions),
        }
        original_sha256 = {
            "goal-tasks": "a95895b5f0d1e9ef10541e4dfd795cdf8f383ce79bdc14ad46883b0adddb0602",
            "novelty": "6652943de46ec52e941ece871dfd9c92c567067729c2136836b5555dabf64963",
            "positions": "05ad7b2640e7ff13b0c70e26863dd36e00dfc5f08f5a8eefabc4e534398651b8",
        }
        for name, block in blocks.items():
            self.assertEqual(hashlib.sha256(block.encode()).hexdigest(), original_sha256[name], name)

    def test_stable_ids(self):
        passport = self.module.PASSPORT
        self.assertEqual(passport.goal.id, "research.goal")
        self.assertEqual([item.id for item in passport.tasks], [f"task.{i}" for i in range(1, 6)])
        self.assertEqual([item.id for item in passport.positions], [f"position.{i}" for i in range(1, 5)])

    def test_metadata_is_exact_and_incomplete_details_stay_empty(self):
        metadata = self.module.METADATA
        self.assertTrue(is_dataclass(metadata))
        self.assertEqual(metadata.author, "Степулёнок Денис Олегович")
        self.assertEqual(metadata.author_short, "Степулёнок Д.О.")
        self.assertEqual(metadata.speciality_code, "2.3.1")
        self.assertEqual(metadata.year, "2026")
        self.assertEqual(metadata.supervisor_name, "Поздняков Сергей Николаевич")
        self.assertEqual(metadata.supervisor_degree, "доктор педагогических наук, доцент")
        self.assertEqual(metadata.supervisor_position, "профессор кафедры алгоритмической математики")
        self.assertEqual(metadata.supervisor_regalia, "")
        self.assertIn("им.~В.~И.~Ульянова", metadata.organization)
        for field in ("council", "council_org", "defense_date", "defense_address",
                      "leading_org", "website", "mailing_date", "secretary"):
            self.assertIsNone(getattr(metadata, field), field)
        self.assertEqual(metadata.opponents, ())
        with self.assertRaises(FrozenInstanceError):
            metadata.author = "другой автор"


class LoyaltyDataTests(unittest.TestCase):
    def setUp(self):
        self.module = required_module("loyalty", "BASE_RULE", "UPDATED_RULE", "bonus", "boundary_rows")

    def test_independent_boundary_oracles(self):
        first = self.module.boundary_rows(self.module.BASE_RULE)
        second = self.module.boundary_rows(self.module.UPDATED_RULE)
        self.assertEqual([(row.amount, row.expected) for row in first],
                         [(9999, 99), (10000, 100), (10001, 200)])
        self.assertEqual([(row.amount, row.expected) for row in second],
                         [(11999, 119), (12000, 120), (12001, 240)])

    def test_strict_threshold_floor_and_zero(self):
        rule = self.module.BASE_RULE
        self.assertEqual((rule.threshold, rule.base_rate, rule.high_rate, rule.denominator), (10000, 100, 200, 10000))
        self.assertEqual(self.module.bonus(0, rule), 0)
        self.assertEqual(self.module.bonus(10000, rule), 100)
        self.assertEqual(self.module.bonus(10099, rule), 201)
        with self.assertRaises(FrozenInstanceError):
            rule.threshold = 1

    def test_money_values_must_be_nonnegative_integers(self):
        for value in (-1, 1.5, True, "10000"):
            with self.assertRaises(ValueError):
                self.module.bonus(value, self.module.BASE_RULE)

    def test_parameter_invariants_q0_q1_Q(self):
        from dataclasses import replace

        zero_base = replace(self.module.BASE_RULE, base_rate=0)
        self.assertEqual(self.module.bonus(10000, zero_base), 0)
        self.assertEqual(self.module.bonus(10001, zero_base), 200)

        invalid_rules = (
            replace(self.module.BASE_RULE, base_rate=-1),
            replace(self.module.BASE_RULE, base_rate=200, high_rate=100),
            replace(self.module.BASE_RULE, base_rate=100, high_rate=100),
            replace(self.module.BASE_RULE, high_rate=20000, denominator=10000),
            replace(self.module.BASE_RULE, threshold=0),
            replace(self.module.BASE_RULE, denominator=0),
        )
        for rule in invalid_rules:
            with self.assertRaises(ValueError):
                self.module.bonus(10000, rule)


class HistoricalMetricsTests(unittest.TestCase):
    def setUp(self):
        self.module = required_module("metrics", "load_metrics")

    def test_recomputed_historical_values_and_source_immutability(self):
        files = [ROOT / "experiment/results/runs.jsonl", ROOT / "experiment/results/runs_k.jsonl"]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
        import_path = sys.path.copy()
        metrics = self.module.load_metrics(ROOT)
        self.assertEqual(sys.path, import_path)
        self.assertEqual(metrics["total_runs"], 264)
        self.assertEqual(metrics["series1"]["n_runs"], 144)
        self.assertEqual(metrics["series2"]["n_runs"], 120)
        self.assertEqual(metrics["series1"]["by_condition"]["A_python"]["pass"], 45)
        self.assertEqual(metrics["series2"]["by_condition"]["K_C_dsl"]["pass"], 39)
        self.assertEqual(metrics["series2"]["by_condition"]["K_B_glossary"]["rate"], 0.775)
        self.assertAlmostEqual(metrics["series2"]["pairs"]["K_C_dsl vs K_B_glossary"]["p_mcnemar"], 0.0078125)
        self.assertEqual(metrics["compactness"]["conditions"]["K_C_dsl"]["compact_median"], 84)
        self.assertIn("не новые прогоны", metrics["compactness"]["method"])
        self.assertEqual(metrics["sensitivity"], json.loads((ROOT / "experiment/results/sensitivity_k.json").read_text()))
        self.assertEqual(metrics["stats"], json.loads((ROOT / "typst/stats.json").read_text()))
        self.assertEqual(before, [hashlib.sha256(path.read_bytes()).hexdigest() for path in files])


class TraceDataTests(unittest.TestCase):
    def setUp(self):
        self.module = required_module("traces", "load_trace_graph")

    def test_graph_uses_passport_and_existing_specs_links(self):
        passport = required_module("passport", "PASSPORT").PASSPORT
        graph = self.module.load_trace_graph(ROOT)
        nodes = {node.id: node for node in graph.nodes}
        edges = {(edge.source, edge.target, edge.kind) for edge in graph.edges}
        self.assertEqual(nodes["research.goal"].label, passport.goal.text)
        self.assertEqual(nodes["task.1"].label, passport.tasks[0].text)
        self.assertEqual(nodes["position.1"].label, passport.positions[0].text)
        self.assertEqual(nodes["result.model"].label, passport.novelty[0].text)
        self.assertEqual(sum(node.kind == "proposition" for node in graph.nodes), 5)
        self.assertEqual(sum(node.kind == "lemma" for node in graph.nodes), 3)
        self.assertEqual(sum(node.kind == "chapter" for node in graph.nodes), 4)
        self.assertTrue(any(node.kind == "conclusion" for node in graph.nodes))
        self.assertIn(("task.2", "result.model", "result"), edges)
        self.assertIn(("result.model", "proof.l3", "evidence"), edges)
        self.assertIn(("study.full_glossary", "source:study.future", "source"), edges)
        self.assertEqual(nodes["study.full_glossary"].status, "план")
        self.assertTrue(all(edge.source in nodes and edge.target in nodes for edge in graph.edges))
        self.assertEqual(len(graph.nodes), len(nodes))
        self.assertEqual(len(graph.edges), len(edges))

    def test_graph_and_nodes_are_immutable(self):
        graph = self.module.load_trace_graph(ROOT)
        with self.assertRaises(FrozenInstanceError):
            graph.nodes = ()
        with self.assertRaises(FrozenInstanceError):
            graph.nodes[0].label = "изменение"

    def test_graph_lookup_and_task_chapter_mapping(self):
        graph = self.module.load_trace_graph(ROOT)
        self.assertEqual(graph.node_by_id("task.1").id, "task.1")
        with self.assertRaises(KeyError):
            graph.node_by_id("missing")
        expected = {("task.1", "chapter.1"), ("task.2", "chapter.2"),
                    ("task.3", "chapter.3"), ("task.4", "chapter.3"),
                    ("task.5", "chapter.4")}
        self.assertEqual({(edge.source, edge.target) for edge in graph.edges
                          if edge.kind == "chapter" and edge.source.startswith("task.")}, expected)

    def test_unknown_reference_is_not_silently_lost(self):
        data = json.loads((ROOT / "specs/dissertation/model.json").read_text())
        data["nodes"][0]["goal_refs"] = ["unknown.goal"]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "specs/dissertation/model.json"
            source.parent.mkdir(parents=True)
            source.write_text(json.dumps(data, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, "unknown.goal"):
                self.module.load_trace_graph(root)


if __name__ == "__main__":
    unittest.main()
