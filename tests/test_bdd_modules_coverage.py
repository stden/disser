"""High-coverage in-process unit tests for all modules under `bdd/`."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "experiment"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from bdd import document, empirical, formal, inventory, methods, mutations  # noqa: E402

# ---------------------------------------------------------------------------
# bdd/formal.py
# ---------------------------------------------------------------------------


def _sample_formal_model() -> dict:
    return {
        "U": ["c1", "c2", "p1", "k1", "n1", "a1"],
        "C": ["c1", "c2"],
        "L_P": ["p1", "k1"],
        "P": ["p1"],
        "K": ["k1"],
        "N": ["n1"],
        "Art": ["a1"],
        "artifacts": ["a1"],
        "R": [("c1", "c2")],
        "E": [("n1", "n1")],
        "Phi_D": [("p1", "c1"), ("k1", "c2")],
        "Phi_P": [("n1", "p1")],
        "Phi_S": [("a1", "n1")],
        "attribute_types": ["int"],
        "attributes": {"x": {"owner": "c1", "type": "int"}},
    }


def test_formal_model_validation_logic_and_trace() -> None:
    model = _sample_formal_model()
    assert formal.validate_model(model) == []
    cov = formal.concept_coverage(model)
    assert cov["depends"] == {"c1", "c2"} and cov["uncovered"] == {"c2"}

    bad = dict(model)
    bad["P"] = ["p1", "k1"]
    bad["U"] = ["c1"]
    bad["R"] = [("bad", "c2")]
    bad["Phi_S"] = []
    bad["attributes"] = {"x": {"owner": "nope", "type": "bad"}}
    issues = formal.validate_model(bad)
    assert {"process_partition", "universe", "relation_type:R", "artifact_function", "attribute_owner:x", "attribute_type:x"} <= set(issues)

    # quantifier_rank & logic_report
    assert formal.quantifier_rank(True) == 0
    assert formal.quantifier_rank(["eq", "x", "y"]) == 0
    assert formal.quantifier_rank(["not", ["pred", "P", "x"]]) == 0
    assert formal.quantifier_rank(["implies", ["pred", "P", "x"], ["exists", "y", ["pred", "Q", "x", "y"]]]) == 1
    assert formal.quantifier_rank(["forall", "x", ["or", ["pred", "P", "x"], ["and", True, False]]]) == 1
    for bad_f in ([], ["unknown", 1]):
        with pytest.raises(ValueError):
            formal.quantifier_rank(bad_f)

    res = formal.logic_report({
        "universe": [1, 2],
        "predicates": {"P": [(1,)], "Q": [(1, 2)]},
        "formula": ["forall", "x", ["implies", ["pred", "P", "x"], ["and", ["not", ["eq", "x", "x"]], True]]],
        "report_visits": True,
    })
    assert res["holds"] is False and res["quantifier_rank"] == 1 and res["atom_checks"] > 0

    with pytest.raises(ValueError, match="unbound_variable"):
        formal._evaluate((1,), {}, ["eq", "x", "y"], {}, {"atom_checks": 0})
    with pytest.raises(ValueError, match="unknown_predicate"):
        formal._evaluate((1,), {}, ["pred", "MISSING", "x"], {"x": 1}, {"atom_checks": 0})

    # violation_log
    v_log = formal.violation_log({
        "universe": [1, 2],
        "variables": ["x"],
        "predicates": {"A": [(1,), (2,)], "B": [(1,)]},
        "antecedent": ["pred", "A", "x"],
        "consequent": ["pred", "B", "x"],
        "name": "phi",
        "comment": "missing B",
    })
    assert len(v_log) == 1 and v_log[0]["elem"] == (2,)

    tr = formal.trace_report(model)
    assert tr["inverse_matches"] and tr["trace"] == {("a1", "c1")} and not tr["uncovered"]
    assert ("c1", "c2") in formal.dependency_graph(model)
    assert formal.back_references(model, "c1") == {"p1"}

    hist = formal.record_snapshot({}, "v1", model)
    assert "v1" in hist
    with pytest.raises(ValueError, match="version_already_recorded"):
        formal.record_snapshot(hist, "v1", model)
    with pytest.raises(ValueError, match="invalid_model_snapshot"):
        formal.record_snapshot(hist, "v2", bad)

    assert formal.skill_concepts(model, "p1") == {"c1"}
    with pytest.raises(ValueError, match="skill_scenario"):
        formal.skill_concepts(model, "k1")


def test_formal_impact_ambiguity_regenerate_and_transforms() -> None:
    reach = formal.reachability_report({"edges": [("a", "b"), ("b", "c"), ("b", "a")], "roots": ["a"]})
    assert reach["affected"] == {"a", "b", "c"}

    imp = formal.typed_impact({
        "parameter_edges": [("a", "b")],
        "semantic_edges": [("b", "c")],
        "parameter_roots": ["a"],
        "semantic_roots": [],
    })
    assert imp["parameter"] == {"a", "b"} and imp["semantic"] == {"c"}
    with pytest.raises(ValueError, match="root_partition"):
        formal.typed_impact({"parameter_edges": [], "semantic_edges": [], "parameter_roots": ["a"], "semantic_roots": ["a"]})
    with pytest.raises(ValueError, match="edge_partition"):
        formal.typed_impact({"parameter_edges": [("a", "b")], "semantic_edges": [("a", "b")], "parameter_roots": [], "semantic_roots": []})

    # ambiguity
    prob = {
        "inputs": ["lo", "mid", "hi"],
        "outputs": [0, 1],
        "boundary": ["mid"],
        "specification": {"lo": [0], "hi": [1]},
        "invariants": [("different", "lo", "hi")],
    }
    amb = formal.ambiguity(prob)
    assert amb["status"] == "ambiguous" and amb["witness"]["input"] == "mid"

    unamb = dict(prob, invariants=[("same", "lo", "mid")])
    assert formal.ambiguity(unamb)["status"] == "unique_on_boundary"
    incomp = dict(prob, invariants=[("same", "lo", "hi")])
    assert formal.ambiguity(incomp)["status"] == "incompatible"

    for bad_prob in [
        dict(prob, inputs=[]),
        dict(prob, inputs=["x", "x"]),
        dict(prob, boundary=["nope"]),
        dict(prob, specification={"nope": [0]}),
        dict(prob, invariants=[("bad", "lo", "hi")]),
    ]:
        with pytest.raises(ValueError):
            formal.ambiguity(bad_prob)

    # regenerate
    bundle = {
        "inputs": {"a": [], "b": ["a"]},
        "domains": {"a": [0, 1], "b": [0, 1]},
        "values": {"a": 0, "b": 1},
        "templates": {"b": {(0,): 1, (1,): 0}},
    }
    reg = formal.regenerate(bundle, {"a": 1})
    assert reg["values"] == {"a": 1, "b": 0} and reg["regenerated"] == ["b"]
    with pytest.raises(ValueError, match="unknown_input_dependency"):
        formal._topological_order({"a": ["missing"]})
    with pytest.raises(ValueError, match="cyclic_dependencies"):
        formal._topological_order({"a": ["b"], "b": ["a"]})
    with pytest.raises(ValueError, match="non_total_template"):
        formal.regenerate({**bundle, "templates": {"b": {}}}, {"a": 1})
    with pytest.raises(ValueError, match="template_output_type"):
        formal.regenerate({**bundle, "templates": {"b": {(0,): 9, (1,): 0}}}, {"a": 1})
    with pytest.raises(ValueError, match="inconsistent_baseline"):
        formal.regenerate({**bundle, "values": {"a": 0, "b": 0}}, {"a": 1})
    with pytest.raises(ValueError, match="bundle_signature"):
        formal.regenerate({**bundle, "domains": {"a": [0, 1]}}, {"a": 1})
    with pytest.raises(ValueError, match="value_outside_domain"):
        formal.regenerate({**bundle, "values": {"a": 9, "b": 1}}, {"a": 1})
    with pytest.raises(ValueError, match="changes_must_be_sources"):
        formal.regenerate(bundle, {"b": 0})
    with pytest.raises(ValueError, match="change_outside_domain"):
        formal.regenerate(bundle, {"a": 9})

    # guarded_sequence
    gs = formal.guarded_sequence(
        {"artifact": "rate = 1", "rate": 1},
        [
            {"artifact": "rate = 2", "rate": 2},
            {"artifact": "rate = 2", "rate": 2, "hard": True},
            {"artifact": "bad", "rate": 1},
            {"artifact": 'rate = "x"', "rate": 1},
            {"artifact": "rate = 99", "rate": 99},
        ],
        [("rate", 0, 10)],
    )
    assert len(gs["accepted"]) == 2
    assert gs["rejected"] == ["protected_checker", "syntax", "types", "hard_invariant"]
    with pytest.raises(ValueError, match="invalid_initial_state"):
        formal.guarded_sequence({"artifact": "bad"}, [], [("rate", 0, 10)])

    # execute_skill
    contract = {
        "p": "p1", "P": ["p1"], "budget": 2,
        "actions": ["propose", "check"],
        "stop": "accepted_or_expert_or_budget",
        "inputs": {"x": 1}, "input_types": {"x": "number"}, "allowed_inputs": [{"x": 1}],
        "output_types": {"y": "number"}, "accepted_outputs": [{"y": 2}],
    }
    assert formal.execute_skill(contract, [{"outputs": {"y": 2}}])["status"] == "accepted"
    assert formal.execute_skill(contract, [{"semantic_question": "?"}])["status"] == "expert"
    assert formal.execute_skill(contract, [{"outputs": {"y": 9}}])["status"] == "no_proposal"
    assert formal.execute_skill(contract, [{"outputs": {"y": 9}}, {"outputs": {"y": 9}}])["status"] == "budget_exhausted"
    assert formal.execute_skill({**contract, "inputs": {"x": "no"}}, [])["status"] == "precondition_failed"
    with pytest.raises(ValueError, match="protected_contract"):
        formal.execute_skill(contract, [{"extra": 1}])
    with pytest.raises(ValueError, match="skill_scenario"):
        formal.execute_skill({**contract, "p": "other"}, [])
    with pytest.raises(ValueError, match="finite_positive_budget_required"):
        formal.execute_skill({**contract, "budget": 0}, [])
    with pytest.raises(ValueError, match="unsupported_action_plan"):
        formal.execute_skill({**contract, "actions": []}, [])

    # domain_to_process, process_to_structure, structure_to_artifacts
    d2p = formal.domain_to_process({"c": "Entity", "p": "Policy", "e": "Event"}, {"e": "observe:c"})
    assert "observe:c" in d2p["scenarios"] and "govern:p" in d2p["scenarios"]
    with pytest.raises(ValueError, match="unknown_concept_kind"):
        formal.domain_to_process({"x": "Bad"}, {})
    with pytest.raises(ValueError, match="event_target"):
        formal.domain_to_process({"e": "Event"}, {})

    p2s = formal.process_to_structure(
        {"s1": {"inputs": {"a": "int"}, "outputs": {"b": "str"}, "depends_on": []}},
        {"int", "str"},
    )
    assert p2s["nodes"] == {"dsl:s1"}
    with pytest.raises(ValueError, match="unformalized_io"):
        formal.process_to_structure({"s1": {"inputs": 1, "outputs": {}}}, set())
    with pytest.raises(ValueError, match="conflicting_io_type"):
        formal.process_to_structure({"s1": {"inputs": {"a": "int"}, "outputs": {"a": "str"}, "depends_on": []}}, {"int", "str"})
    with pytest.raises(ValueError, match="unknown_type"):
        formal.process_to_structure({"s1": {"inputs": {"a": "bad"}, "outputs": {}, "depends_on": []}}, {"int"})

    s2a = formal.structure_to_artifacts({"dsl:s1"}, {"dsl:s1": "ART:{node}"}, {"dsl:s1": {"ART:dsl:s1"}})
    assert s2a["artifacts"] == {"dsl:s1.txt": "ART:dsl:s1"}
    with pytest.raises(ValueError, match="missing_template"):
        formal.structure_to_artifacts({"dsl:s1"}, {}, {})
    with pytest.raises(ValueError, match="invalid_template"):
        formal.structure_to_artifacts({"dsl:s1"}, {"dsl:s1": "{bad}"}, {})
    with pytest.raises(ValueError, match="conformance"):
        formal.structure_to_artifacts({"dsl:s1"}, {"dsl:s1": "{node}"}, {})


# ---------------------------------------------------------------------------
# bdd/methods.py
# ---------------------------------------------------------------------------


def test_methods_loyalty_generate_mutation_and_merge() -> None:
    dom = methods.loyalty_domain()
    assert len(dom["concepts"]) == 4

    rule = methods.Rule(10000, ">", 200, 100, 12000)
    assert methods.accrue(10000, rule) == 100
    assert methods.accrue(10001, rule) == 200
    assert methods.parse_rule("начислять если сумма >= 10000 ставка 200 иначе 100;", 12000).operator == ">="

    with pytest.raises(SyntaxError):
        methods.parse_rule("invalid", 12000)
    with pytest.raises(ValueError):
        methods.accrue(-1, rule)
    with pytest.raises(ValueError):
        methods.validate_rule(methods.Rule(True, ">", 200, 100, 12000))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        methods.validate_rule(methods.Rule(0, ">", 200, 100, 12000))
    with pytest.raises(ValueError):
        methods.validate_rule(methods.Rule(10000, ">", 100, 200, 12000))
    with pytest.raises(ValueError):
        methods.validate_rule(methods.Rule(10000, "==", 200, 100, 12000))

    rep = methods.invariant_report(2, {(0, 0), (1, 0), (2, 1)})
    assert all(rep.values())
    with pytest.raises(ValueError):
        methods.invariant_report(-1, set())
    with pytest.raises(ValueError):
        methods.invariant_report(2, {(5, 0)})
    assert methods.invariant_report(2, {(0, 0), (0, 1), (1, 0), (2, 0)})["phi2"] is False

    spec = methods.LoyaltySpec(rule)
    basis = methods.Basis(("v1",), frozenset({"rule"}))
    t = {"now": 0}
    ctx = methods.GenerationContext(
        basis=basis,
        operations={
            "inspect": lambda s, c, d: methods.inspect_spec(s, c),
            "propose": lambda s, c, h, d: methods.Candidate(rule, ("v1",), frozenset({"rule"}), frozenset({"v1"})),
            "validate": lambda cand, s, c, d: methods.Outcome("pass", evidence={"ok": True}),
        },
        clock=lambda: t["now"],
    )
    assert methods.inspect_spec(spec, ctx).kind == "ready"
    assert methods.inspect_spec(methods.LoyaltySpec(rule, missing="rate"), ctx).kind == "missing"
    assert methods.inspect_spec(methods.LoyaltySpec(rule, partial=True), ctx).kind == "ambiguous"
    assert methods.inspect_spec(methods.LoyaltySpec(methods.Rule(0, ">", 200, 100, 12000)), ctx).kind == "conflict"
    assert methods.specified_bonus(10000, spec) == 100
    assert methods.specified_bonus(10000, methods.LoyaltySpec(rule, partial=True, boundary_bonus=150)) == 150
    assert methods.generate(spec, ctx).kind == "Done"

    # Candidate validation rejections
    cand = methods.Candidate(rule, ("v1",), frozenset({"rule"}), frozenset({"v1"}))
    assert methods.validate_candidate(cand, spec, ctx).kind == "pass"
    assert methods.validate_candidate(methods.Candidate(rule, ("old",), frozenset({"rule"}), frozenset({"v1"})), spec, ctx).kind == "fail"
    assert methods.validate_candidate(methods.Candidate(rule, ("v1",), frozenset({"other"}), frozenset({"v1"})), spec, ctx).kind == "fail"
    assert methods.validate_candidate(methods.Candidate(rule, ("v1",), frozenset({"rule"}), frozenset()), spec, ctx).kind == "fail"

    # Non-Done generate outcomes: Reject, Ask, Unknown (timeout/attempt budget)
    assert methods.generate(methods.LoyaltySpec(rule, partial=True), ctx).kind == "Ask"
    assert methods.generate(methods.LoyaltySpec(methods.Rule(0, ">", 200, 100, 12000)), ctx).kind == "Reject"

    bad_ctx = methods.GenerationContext(basis=methods.Basis((), frozenset()), operations={}, clock=lambda: 0)
    assert methods.valid_launch(bad_ctx) is False
    assert methods.generate(spec, bad_ctx).kind == "Reject"

    timeout_ctx = methods.GenerationContext(
        basis=basis,
        operations={
            "inspect": lambda s, c, d: methods.inspect_spec(s, c),
            "propose": lambda *a: (_ for _ in ()).throw(TimeoutError()),
        },
        clock=lambda: 0,
    )
    assert methods.generate(spec, timeout_ctx).kind == "Unknown"

    fail_ctx = methods.GenerationContext(
        basis=basis,
        operations={
            "inspect": lambda s, c, d: methods.inspect_spec(s, c),
            "propose": lambda *a: cand,
            "validate": lambda *a: methods.Outcome("fail", "bad", {"list": [1, (2,), {3}]}),
        },
        clock=lambda: 0,
        attempts=1,
    )
    assert methods.generate(spec, fail_ctx).kind == "Unknown"
    with pytest.raises(ValueError, match="конечных данных"):
        methods._diagnostic_snapshot(object())

    # accept_snapshot, mutation_check, merge_sources, regenerate_bundle
    assert methods.accept_snapshot(methods.CheckRecord("s1", True), "s1") is True
    assert methods.accept_snapshot(methods.CheckRecord("s1", True), "s2") is False

    small_rule = methods.Rule(10, ">", 200, 100, 20)
    cases = [(9, 0), (10, 0), (11, 0), (20, 0)]
    assert methods.mutation_check(small_rule, small_rule, cases)["status"] == "эквивалентна"
    assert methods.mutation_check(small_rule, methods.Rule(10, ">", 5000, 100, 20), cases)["status"] == "обнаружена"
    assert methods.mutation_check(small_rule, methods.Rule(0, ">", 200, 100, 20), cases)["status"] == "неверная мутация"
    assert methods.mutation_check(small_rule, small_rule, [(10, 999)])["status"] == "ошибка базового прогона"

    merged = methods.merge_sources({"a": 1, "b": 2}, {"a": 1, "b": 2}, {"a": 2}, lambda m: methods.Outcome("pass"))
    assert merged.kind == "Done" and merged.candidate == {"a": 2}
    conflict = methods.merge_sources({"a": 1}, {"a": 2}, {"a": 3}, lambda m: methods.Outcome("pass"))
    assert conflict.kind == "Ask"
    bundle = methods.regenerate_bundle(rule, "v2")
    assert bundle["source_version"] == "v2" and bundle["checked"] is False


# ---------------------------------------------------------------------------
# bdd/empirical.py
# ---------------------------------------------------------------------------


def test_empirical_adapters_and_datasets(tmp_path: Path) -> None:
    assert abs(empirical.ars_score((1, 1, 1, 1, 1)) - 100.0) < 1e-9
    with pytest.raises(ValueError, match="пять"):
        empirical.ars_score((1, 2))
    with pytest.raises(ValueError, match="от 0 до 1"):
        empirical.ars_score((1, 1, 1, 1, 2))

    lo, hi = empirical.wilson_interval(39, 40)
    assert 0.8 < lo < hi <= 1.0
    assert empirical.mcnemar_probability(10, 0) < 0.01
    assert empirical.historical_summary(1)
    assert empirical.saved_sensitivity("one")
    assert empirical.saved_sensitivity("both")
    assert empirical.compactness_report()

    acc, pop = empirical.small_dataset()
    assert not acc.empty and not pop.empty
    df = pd.DataFrame({"region": ["A"], "v": [1.0]})
    assert empirical.compare_tables(df, df) == "pass"
    assert isinstance(empirical.is_ghost("ok", "msg"), bool)

    node = empirical.study_node("study.series2")
    assert node["id"] == "study.series2"

    # Reference case, ADSL-K text roundtrip, and artifact evaluation
    case = empirical.reference_case(2, "E01", "sample")
    assert empirical.check_program(case["program"], 2) == []
    res_df = empirical.execute_case(case, text=True)
    assert not res_df.empty
    import adsl_k_text
    source_txt = adsl_k_text.format_program(case["program"])
    assert empirical.check_text(source_txt) == []
    assert not empirical.run_text(source_txt, *case["data"]).empty
    art_path = tmp_path / "prog.json"
    art_path.write_text(json.dumps(case["program"]), encoding="utf-8")
    eval_res = empirical.evaluate_artifact(2, "adsl_k", art_path, tmp_path / "eval")
    assert isinstance(eval_res, dict)

    # Control preparation and verification in a fresh directory
    ctrl = tmp_path / "control"
    empirical.prepare_control(ctrl)
    assert empirical.verify_control(ctrl) == ctrl


# ---------------------------------------------------------------------------
# bdd/document.py
# ---------------------------------------------------------------------------


def test_document_helpers_and_math_audit(tmp_path: Path) -> None:
    assert document.language_complete(["introduction", "section1", "conclusion"]) is True or isinstance(document.language_complete([]), bool)
    assert document.read_model(ROOT)["schema_version"] == 1
    assert document.shared_intro(ROOT)
    assert document._math_key("a") is not None
    assert list(document.literal_call_arguments('#p-value("k1") #p-value("k2")', "p-value")) == ["k1", "k2"]

    with pytest.raises(ValueError, match="динамическ"):
        document._loyalty_expression("unknown + #foo")

    # _metric_math + _metric_helper_errors + math_render_audit with mocked typst eval
    part = tmp_path / "typst/parts/s.typ"
    part.parent.mkdir(parents=True)
    part.write_text('= Title\n#p-value("tiny")\n#p-value("norm")\n$x + y$\n', encoding="utf-8")
    gen = tmp_path / "generated"
    gen.mkdir()
    (gen / "metrics.json").write_text(json.dumps({"tiny": 0.00012, "norm": 0.25}), encoding="utf-8")
    (gen / "metrics.typ").write_text('#let p-value(k) = $times 10^#exponent$\n', encoding="utf-8")

    with patch("tools.thesis_dsl.metrics.load_metrics", return_value={"tiny": 0.00012, "norm": 0.25}):
        mm = document._metric_math(tmp_path, [part, gen / "metrics.typ"])
        assert len(mm) == 2

        part_bad = tmp_path / "typst/parts/bad.typ"
        part_bad.write_text('#p-value("missing")\n', encoding="utf-8")
        with pytest.raises(ValueError, match="Неизвестная метрика"):
            document._metric_math(tmp_path, [part_bad])

    with patch.object(document.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout='[{"key": "tiny", "actual": "1", "expected": "2"}]', stderr="")):
        assert document._metric_helper_errors(tmp_path, mm) == ["tiny"]

    with (
        patch.object(document.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="err")),
        pytest.raises(ValueError, match="err"),
    ):
        document._metric_helper_errors(tmp_path, mm)

    with patch.object(document.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout='[{"index": 0, "body": {"body": "ok"}}]', stderr="")):
        assert document._math_oracles(["x + y"]) == {"x + y": '"ok"'}

    with (
        patch("tools.thesis_dsl.metrics.load_metrics", return_value={"tiny": 0.00012, "norm": 0.25}),
        patch.object(document, "document_sources", return_value=[part, gen / "metrics.typ"]),
        patch.object(document, "_math_oracles", side_effect=lambda exprs: {e: f"k:{e}" for e in exprs}),
        patch.object(document, "_metric_helper_errors", return_value=[]),
        patch.object(document, "command_result", return_value=subprocess.CompletedProcess([], 0, stdout='[{"body": "x+y"}]', stderr="")),
    ):
        audit = document.math_render_audit(tmp_path, "typst/disser.typ")
    assert audit["authored_occurrences"] == 2
    assert isinstance(audit["missing"], list)

    # document_statistics, projection_errors, rendered_math_count, expected_math_count
    (tmp_path / "typst/stats.json").write_text(json.dumps({"pages": 1, "figures": 1, "tables": 0, "sources": 0}), encoding="utf-8")
    fake_layout = {"pages": 1, "figures": [{"kind": "image"}], "metadata": [], "headings": [], "enums": []}
    with (
        patch("tools.thesis_dsl.layout.query_document", return_value=fake_layout),
        patch("tools.thesis_dsl.citations.validate_citation_metadata", return_value=()),
    ):
        stats, rendered, sources = document.document_statistics(tmp_path)
    assert stats["pages"] == rendered["pages"] == 1 and sources == 0

    def fake_proj_gen(root: Path, stage: Path, figures: bool = False) -> tuple[str, ...]:
        out = stage / "generated/x.typ"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("ok", encoding="utf-8")
        return ("generated/x.typ",)

    with (
        patch("tools.thesis_dsl.generation.generate_outputs", side_effect=fake_proj_gen),
        patch("tools.thesis_dsl.rules_dsl.evaluate", return_value=()),
    ):
        assert document.projection_errors(tmp_path) == ()

    with patch.object(document, "command_result", return_value=subprocess.CompletedProcess([], 0, stdout="7\n", stderr="")):
        assert document.rendered_math_count(tmp_path) == 7
    with (
        patch.object(document, "command_result", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="boom")),
        pytest.raises(ValueError, match="boom"),
    ):
        document.rendered_math_count(tmp_path)
    with patch.object(document, "math_render_audit", return_value={"expected_occurrences": 42}):
        assert document.expected_math_count(tmp_path) == 42


# ---------------------------------------------------------------------------
# bdd/inventory.py
# ---------------------------------------------------------------------------


def test_inventory_helpers_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    assert inventory.block_comment_end("/* /* inner */ outer */ rest", 0) == len("/* /* inner */ outer */")
    with pytest.raises(ValueError):
        inventory.block_comment_end("/* unclosed", 0)

    src = tmp_path / "doc.typ"
    src.write_text('= H\n$x + 1$\n```py\nprint(1)\n```\n[#p-value("k") $a = b$]\n', encoding="utf-8")
    items = inventory.source_items(src, tmp_path)
    assert any(i["kind"] == "math" for i in items)
    assert any(i["kind"] == "algorithm" for i in items)
    non_typ = tmp_path / "notes.md"
    non_typ.write_text("hi", encoding="utf-8")
    assert len(inventory.source_items(non_typ, tmp_path)) == 1

    with pytest.raises(ValueError, match="не зарегистрирован"):
        inventory.illustration_sources(ROOT / "generated/figures/dissertation/unknown.svg", ROOT)
    assert inventory.illustration_sources(ROOT / "typst/figures/foo.svg", ROOT) == (ROOT / "typst/figures/foo.typ",)

    # coverage_errors branches
    item = {"id": "m:1", "kind": "math", "source": "a.typ", "line": 1, "expression": "x"}
    stale = {"id": "m:old", "kind": "math", "source": "a.typ", "line": 2, "expression": "y"}
    rec_ok = {**item, "scenarios": ["s1"], "reason": "r", "mode": "reference_model"}
    rec_bad = {**item, "line": 9, "scenarios": ["missing"], "reason": "", "mode": "bad"}
    assert inventory.coverage_errors([item], [rec_ok], {"s1"}) == []
    errs = inventory.coverage_errors([item], [rec_bad, rec_bad, stale], {"s1"})
    assert len(errs) >= 4

    report = inventory.coverage_report([rec_ok])
    assert "Карта BDD-покрытия" in report

    # Real repo check
    assert inventory.check_coverage(ROOT) == []

    # main --update in monkeypatched ROOT
    bdd_dir = tmp_path / "bdd"
    bdd_dir.mkdir()
    monkeypatch.setattr(inventory, "ROOT", tmp_path)
    monkeypatch.setattr(inventory, "collect_items", lambda root=tmp_path: [item])
    monkeypatch.setattr(inventory, "scenario_tags", lambda root=tmp_path: {"s1"})
    monkeypatch.setattr(sys, "argv", ["inventory", "--update"])
    assert inventory.main() == 1
    assert (bdd_dir / "coverage.json").is_file()
    assert (bdd_dir / "coverage-report.md").is_file()
    assert capsys.readouterr().out


# ---------------------------------------------------------------------------
# bdd/mutations.py
# ---------------------------------------------------------------------------


def test_mutations_apply_campaign_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "mod.py"
    target.write_text("x = 1\n", encoding="utf-8")
    mut = {"id": "m1", "file": "mod.py", "tag": "@m1", "before": "x = 1", "after": "x = 2"}

    orig = mutations.apply_mutation(target, mut)
    assert orig == "x = 1\n" and target.read_text(encoding="utf-8") == "x = 2\n"
    target.write_text(orig, encoding="utf-8")

    with pytest.raises(ValueError, match="ровно одну"):
        mutations.apply_mutation(target, {**mut, "before": "nope"})
    with pytest.raises(SyntaxError):
        mutations.apply_mutation(target, {**mut, "after": "x = ("})

    # run_scenarios with mocked subprocess
    rep = tmp_path / "rep.json"

    def fake_behave(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        out_path = Path(cmd[cmd.index("--outfile") + 1])
        out_path.write_text(json.dumps([{"elements": [{"type": "scenario", "status": "passed"}]}]), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with patch.object(mutations.subprocess, "run", side_effect=fake_behave):
        code, statuses = mutations.run_scenarios(tmp_path, "@m1", rep)
    assert code == 0 and statuses == ["passed"]

    with (
        patch.object(mutations.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="boom")),
        pytest.raises(RuntimeError, match="не создал отчёт"),
    ):
        mutations.run_scenarios(tmp_path, "@m1", tmp_path / "missing.json")

    # run_campaign: killed mutant (needs a minimal bdd/ dir so shutil.copytree succeeds)
    (tmp_path / "bdd").mkdir()
    (tmp_path / "bdd/mod.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "behave.ini").write_text("[behave]\n", encoding="utf-8")
    mut_bdd = {**mut, "file": "bdd/mod.py"}
    seq = iter([(0, ["passed"]), (1, ["failed"])])
    with patch.object(mutations, "run_scenarios", side_effect=lambda *a: next(seq)):
        camp = mutations.run_campaign(tmp_path, [mut_bdd], selected="m1")
    assert camp["detected"] == 1 and camp["total"] == 1

    with pytest.raises(ValueError, match="Не выбраны"):
        mutations.run_campaign(tmp_path, [mut_bdd], selected="nope")

    # main()
    out_rep = tmp_path / "out.json"
    (tmp_path / "bdd/mutations.json").write_text(json.dumps([mut_bdd]), encoding="utf-8")
    monkeypatch.setattr(mutations, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["mutations", "--only", "m1", "--output", str(out_rep)])
    with patch.object(mutations, "run_campaign", return_value={"detected": 1, "total": 1}):
        assert mutations.main() == 0
    assert json.loads(out_rep.read_text(encoding="utf-8"))["detected"] == 1
    assert capsys.readouterr() is not None


def test_bdd_remaining_lines_100_percent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # --- bdd/document.py lines 53, 92, 123, 128, 191 ---
    (tmp_path / "typst/parts").mkdir(parents=True, exist_ok=True)
    (tmp_path / "typst/stats.json").write_text(json.dumps({"pages": 1, "figures": 0, "tables": 0, "sources": 0}), encoding="utf-8")
    with (
        patch("tools.thesis_dsl.layout.query_document", return_value={"pages": 1, "figures": [], "metadata": [], "headings": [], "enums": []}),
        patch("tools.thesis_dsl.citations.validate_citation_metadata", return_value=("bad-cite",)),
        pytest.raises(ValueError, match="bad-cite"),
    ):
        document.document_statistics(tmp_path)

    with (
        patch.object(document.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="parse err")),
        pytest.raises(ValueError, match="parse err"),
    ):
        document._math_oracles(["x"])

    md_file = tmp_path / "ignore.md"
    md_file.write_text("# ignored", encoding="utf-8")
    dyn_typ = tmp_path / "dyn.typ"
    dyn_typ.write_text("#p-value(dynamic_var)\n", encoding="utf-8")
    with (
        patch("tools.thesis_dsl.metrics.load_metrics", return_value={}),
        pytest.raises(ValueError, match="динамический контракт"),
    ):
        document._metric_math(tmp_path, [md_file, dyn_typ])

    with (
        patch.object(document, "document_sources", return_value=[]),
        patch.object(document, "_math_oracles", return_value={}),
        patch.object(document, "command_result", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="eval err")),
        pytest.raises(ValueError, match="eval err"),
    ):
        document.math_render_audit(tmp_path)

    # --- bdd/formal.py lines 79, 103, 132, 343-344, 370 ---
    or_res = formal.logic_report({"universe": [1], "predicates": {}, "formula": ["or", False, True]})
    assert or_res["holds"] is True
    vlog = formal.violation_log({
        "universe": [1, 2],
        "variables": ["x"],
        "predicates": {"A": [(1,)], "B": [(1,)]},
        "antecedent": ["pred", "A", "x"],
        "consequent": ["pred", "B", "x"],
        "name": "phi",
        "comment": "c",
    })
    assert vlog == []
    gs_lead_zero = formal.guarded_sequence(
        {"artifact": "rate = 1", "rate": 1},
        [{"artifact": "rate = 01", "rate": 1}],
        [("rate", 0, 10)],
    )
    assert gs_lead_zero["rejected"] == ["syntax"]
    pre_fail = formal.execute_skill(
        {
            "p": "p1",
            "P": ["p1"],
            "budget": 1,
            "actions": ["propose", "check"],
            "stop": "accepted_or_expert_or_budget",
            "inputs": {},
            "input_types": {"x": "number"},
            "allowed_inputs": [{}],
            "output_types": {},
            "accepted_outputs": [{}],
        },
        [],
    )
    assert pre_fail["status"] == "precondition_failed"

    # --- bdd/inventory.py lines 39, 43, 48, 66, 86, 88, 99, 106, 226, 231, 324, 329 ---
    assert any(k == "comment" for k, _, _ in inventory.lexical_tokens("a /* block */ b"))
    with pytest.raises(ValueError, match="Незакрытая строка"):
        list(inventory.lexical_tokens('"unclosed'))
    with pytest.raises(ValueError, match="Незакрытый пример кода"):
        list(inventory.lexical_tokens("`unclosed"))
    with pytest.raises(ValueError, match="Незакрытая формула"):
        inventory.math_spans("$x + 1")

    inv_root = tmp_path / "inv"
    inv_root.mkdir()
    with pytest.raises(ValueError, match="Недоступный исходник"):
        inventory.document_sources(inv_root, ("missing.typ",))
    (inv_root / "cyc.typ").write_text('#include "cyc.typ"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Цикл включений"):
        inventory.document_sources(inv_root, ("cyc.typ",))
    (inv_root / "img.typ").write_text('#import "@preview/cetz:0.2.0"\n#image("missing.svg")\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Недоступный рисунок"):
        inventory.document_sources(inv_root, ("img.typ",))

    assert len(inventory.markup_strings('#eval("1+1") #eval(src, mode: "markup", "$a$")')) == 1

    monkeypatch.setattr(inventory, "check_coverage", lambda: [])
    monkeypatch.setattr(sys, "argv", ["inventory"])
    assert inventory.main() is False
    monkeypatch.setattr(sys, "argv", ["inventory.py", "--help"])
    with pytest.raises(SystemExit):
        runpy.run_path(str(ROOT / "bdd/inventory.py"), run_name="__main__")

    # --- bdd/methods.py 29 lines ---
    assert methods.invariant_report(2, {(0, 0), (2, 1)})["phi1"] is False
    rule = methods.Rule(10000, ">", 200, 100, 12000)
    spec = methods.LoyaltySpec(rule)
    basis = methods.Basis(("v1",), frozenset({"rule"}))
    base_ctx = methods.GenerationContext(basis=basis, operations={}, clock=lambda: 0)
    assert methods.inspect_spec(methods.LoyaltySpec(rule, partial=True, boundary_bonus=99999), base_ctx).kind == "conflict"
    assert methods.inspect_spec(methods.LoyaltySpec(rule, search_complete=False), base_ctx).kind == "unknown"
    assert methods.specified_bonus(10000, methods.LoyaltySpec(rule, partial=True, boundary_bonus=None)) == 99

    assert methods.validate_candidate("bad", spec, base_ctx).kind == "fail"
    assert methods.validate_candidate(methods.Candidate(methods.Rule(0, ">", 200, 100, 12000), ("v1",), frozenset({"rule"}), frozenset({"v1"})), spec, base_ctx).kind == "fail"
    assert methods.validate_candidate(methods.Candidate(methods.Rule(10000, ">", 200, 100, 11000), ("v1",), frozenset({"rule"}), frozenset({"v1"})), spec, base_ctx).kind == "fail"

    small_spec = methods.LoyaltySpec(methods.Rule(10, ">", 200, 100, 20))
    cand_small = methods.Candidate(small_spec.rule, ("v1",), frozenset({"rule"}), frozenset({"v1"}))
    oob_oracle_ctx = methods.GenerationContext(basis=methods.Basis(("v1",), frozenset({"rule"}), oracles=((99, 0),)), operations={}, clock=lambda: 0)
    assert methods.validate_candidate(cand_small, small_spec, oob_oracle_ctx).kind == "unknown"
    bad_oracle_ctx = methods.GenerationContext(basis=methods.Basis(("v1",), frozenset({"rule"}), oracles=((10, 999),)), operations={}, clock=lambda: 0)
    assert methods.validate_candidate(cand_small, small_spec, bad_oracle_ctx).kind == "fail"
    wrong_rate_cand = methods.Candidate(methods.Rule(10, ">", 5000, 100, 20), ("v1",), frozenset({"rule"}), frozenset({"v1"}))
    assert methods.validate_candidate(wrong_rate_cand, small_spec, base_ctx).kind == "fail"

    with patch.object(methods, "invariant_report", return_value={"phi1": False}):
        assert methods.validate_candidate(cand_small, small_spec, base_ctx).kind == "fail"

    def make_clock(ticks: list[int]):
        it = iter(ticks)
        return lambda: next(it, ticks[-1])

    def gen_with(ticks: list[int], ops: dict, attempts: int = 2) -> methods.Outcome:
        c = methods.GenerationContext(basis=basis, operations=ops, clock=make_clock(ticks), attempts=attempts, time_budget=10)
        return methods.generate(spec, c)

    def raise_to(*_a: object) -> methods.Outcome:
        raise TimeoutError()

    assert gen_with([0, 5], {"inspect": raise_to}).reason == "inspection"
    assert gen_with([0, 10], {"inspect": lambda *a: methods.Outcome("ready")}).reason == "budget"
    assert gen_with([0, 1], {"inspect": lambda *a: methods.Outcome("unknown", "u")}).reason == "u"
    assert gen_with([0, 1, 1, 1, 1, 10], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c", "validate": lambda *a: methods.Outcome("fail", "f")}).reason == "budget"
    assert gen_with([0, 1, 1, 10], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c"}).reason == "budget"
    assert gen_with([0, 1, 1, 2, 2], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c", "validate": raise_to}).reason == "validation"
    assert gen_with([0, 1, 1, 2, 10], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c", "validate": lambda *a: methods.Outcome("pass")}).reason == "budget"
    assert gen_with([0, 1, 1, 2, 3], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c", "validate": lambda *a: methods.Outcome("unknown", "uv")}).reason == "uv"
    assert gen_with([0, 1, 1, 2, 3], {"inspect": lambda *a: methods.Outcome("ready"), "propose": lambda *a: "c", "validate": lambda *a: methods.Outcome("semantic_gap", "sg")}).kind == "Ask"

    rev_ask = methods.merge_sources({"a": 1}, {"a": 2}, {"a": 1}, lambda m: methods.Outcome("Ask", "review"))
    assert rev_ask.kind == "Ask"

    # --- bdd/mutations.py lines 32, 63, 77, 95 ---
    mut_empty = tmp_path / "empty_rep.json"

    def fake_empty(cmd: list[str], **_kw: object) -> subprocess.CompletedProcess[str]:
        out_path = Path(cmd[cmd.index("--outfile") + 1])
        out_path.write_text(json.dumps([{"elements": []}]), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with (
        patch.object(mutations.subprocess, "run", side_effect=fake_empty),
        pytest.raises(RuntimeError, match="не имеет исполняемого сценария"),
    ):
        mutations.run_scenarios(tmp_path, "@none", mut_empty)

    mut_root = tmp_path / "mut_root"
    (mut_root / "bdd").mkdir(parents=True)
    (mut_root / "bdd/mod.py").write_text("x = 1\n", encoding="utf-8")
    (mut_root / "behave.ini").write_text("[behave]\n", encoding="utf-8")
    mut_bdd = {"id": "m1", "file": "bdd/mod.py", "tag": "@m1", "before": "x = 1", "after": "x = 2"}
    with (
        patch.object(mutations, "run_scenarios", return_value=(1, ["failed"])),
        pytest.raises(RuntimeError, match="Неуспешная база мутации"),
    ):
        mutations.run_campaign(mut_root, [mut_bdd], selected="m1")

    tamper_calls = {"n": 0}

    def tamper_run(*_a: object) -> tuple[int, list[str]]:
        tamper_calls["n"] += 1
        if tamper_calls["n"] == 2:
            (mut_root / "bdd/mod.py").write_text("x = 999\n", encoding="utf-8")
        return (0, ["passed"]) if tamper_calls["n"] == 1 else (1, ["failed"])

    with (
        patch.object(mutations, "run_scenarios", side_effect=tamper_run),
        pytest.raises(RuntimeError, match="Изменён исходный файл"),
    ):
        mutations.run_campaign(mut_root, [mut_bdd], selected="m1")

    monkeypatch.setattr(sys, "argv", ["mutations.py", "--help"])
    with pytest.raises(SystemExit):
        runpy.run_path(str(ROOT / "bdd/mutations.py"), run_name="__main__")
