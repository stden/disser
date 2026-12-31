"""High-coverage unit tests for `tools/thesis_dsl/` modules."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
import warnings
from pathlib import Path
from unittest.mock import patch

import pytest

from tools.thesis_dsl import (
    __main__ as dsl_main,
)
from tools.thesis_dsl import (
    build as dsl_build,
)
from tools.thesis_dsl import (
    citations,
    docx,
    generation,
    layout,
    loyalty,
    metrics,
    pilot,
    rules_dsl,
    traces,
)

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# build.py
# ---------------------------------------------------------------------------


def test_build_regenerate_and_convergence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stats_path = tmp_path / "typst/stats.json"
    stats_path.parent.mkdir(parents=True)
    stats_path.write_text(json.dumps({"pages": 10}), encoding="utf-8")

    with (
        patch.object(dsl_build, "generate_outputs", return_value=("a.typ",)) as gen_mock,
        patch.object(dsl_build, "apply_outputs") as app_mock,
    ):
        dsl_build.regenerate(tmp_path, figures=False)
        gen_mock.assert_called_once()
        app_mock.assert_called_once()

    # Converges on 1st attempt
    with (
        patch.object(dsl_build, "regenerate"),
        patch.object(dsl_build.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)),
    ):
        dsl_build.build(tmp_path, ("--font-path", "/fonts"))
    assert "согласованы" in capsys.readouterr().out

    # Converges on 2nd attempt
    calls = {"n": 0}

    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if "export_stats.py" in cmd[-1]:
            calls["n"] += 1
            if calls["n"] == 1:
                stats_path.write_text(json.dumps({"pages": 11}), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0)

    with (
        patch.object(dsl_build, "regenerate"),
        patch.object(dsl_build.subprocess, "run", side_effect=fake_run),
    ):
        dsl_build.build(tmp_path)
    assert calls["n"] == 2

    # Never stabilizes -> raises after 3 attempts
    step = {"n": 0}

    def diverge_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if "export_stats.py" in cmd[-1]:
            step["n"] += 1
            stats_path.write_text(json.dumps({"pages": 20 + step["n"]}), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0)

    with (
        patch.object(dsl_build, "regenerate"),
        patch.object(dsl_build.subprocess, "run", side_effect=diverge_run),
        pytest.raises(ValueError, match="не стабилизировались"),
    ):
        dsl_build.build(tmp_path)

    # CLI branches
    with patch.object(dsl_build, "regenerate") as r_mock:
        monkeypatch.setattr(sys, "argv", ["build", "--projections-only"])
        dsl_build.main()
        r_mock.assert_called_once()
    with patch.object(dsl_build, "build") as b_mock:
        monkeypatch.setattr(sys, "argv", ["build", "--extra"])
        dsl_build.main()
        b_mock.assert_called_once_with(dsl_build.ROOT, ["--extra"])


# ---------------------------------------------------------------------------
# loyalty.py (100%)
# ---------------------------------------------------------------------------


def test_loyalty_non_int_and_invariant_sweep() -> None:
    with pytest.raises(ValueError, match="целым"):
        loyalty.bonus(100, loyalty.LoyaltyRule(10000, 1.5, 200, 10000))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="целым"):
        loyalty.bonus(100.5, loyalty.LoyaltyRule(10000, 100, 200, 10000))  # type: ignore[arg-type]

    # Exhaustive sweep verifying monotonicity (phi_3) and proportionality bound (phi_4)
    for Q in (100, 1000):
        for q0 in (0, 10):
            for q1 in (q0 + 1, Q):
                rule = loyalty.LoyaltyRule(500, q0, q1, Q)
                prev = -1
                for amount in (0, 1, 499, 500, 501, 1000):
                    val = loyalty.bonus(amount, rule)
                    assert 0 <= val <= amount
                    assert val >= prev
                    prev = val


# ---------------------------------------------------------------------------
# metrics.py (100%) & series2_robustness
# ---------------------------------------------------------------------------


def test_metrics_sign_pair_and_series2_robustness() -> None:
    by_task_ties = {"T1": {"a": "1/4", "b": "1/4"}, "T2": {"a": "2/4", "b": "2/4"}}
    all_ties = metrics._sign_pair(by_task_ties, "a", "b")
    assert all_ties["wins"] == 0 and all_ties["losses"] == 0 and all_ties["p_sign"] == 1.0

    by_task_mixed = {
        "T1": {"a": "4/4", "b": "2/4"},
        "T2": {"a": "1/4", "b": "3/4"},
        "T3": {"a": "0/4", "b": "2/4"},
        "T4": {"a": "3/4", "b": "3/4"},
    }
    mixed = metrics._sign_pair(by_task_mixed, "a", "b")
    assert mixed["wins"] == 1 and mixed["losses"] == 2 and mixed["ties"] == 1 and 0.0 < mixed["p_sign"] <= 1.0

    loaded = metrics.load_metrics(ROOT)
    rob = loaded["series2_robustness"]
    assert 0.0 <= rob["bonferroni_dsl_vs_glossary_p"] <= 1.0
    assert rob["sign_glossary_vs_none"]["n_tasks"] == 10
    assert rob["sign_dsl_vs_glossary"]["n_tasks"] == 10

    # Operational metrics, pilot metrics, and self-verification metrics
    op = loaded["operational"]
    assert op["series1"]["A_python"]["n"] == 48
    assert op["series1"]["B_spec"]["median_wall_s"] > op["series1"]["A_python"]["median_wall_s"]
    assert op["series2"]["K_C_dsl"]["pass_both_pct"] == 95.0
    assert op["series2"]["K_A_none"]["pass_both_pct"] == 15.0
    assert "median_output_tokens" in op["series1"]["A_python"]
    assert "median_output_tokens" not in op["series2"]["K_C_dsl"]
    assert op["ratios"]["s2_none_vs_dsl_cost_per_pass"] > 1.0

    # Edge case: zero passes and missing optional directories
    empty_op = metrics._operational_condition([
        {"task": "T1", "model": "m", "outcome": "fail", "wall_s": 1.0, "num_turns": 2, "cost_usd": 0.1}
    ])
    assert empty_op["cost_per_pass_usd"] == 0.0 and empty_op["pair_count"] == 0
    assert loaded["pilot"]["skills"] == 31
    assert loaded["pilot"]["mcp_tools"] == 12
    assert loaded["verification"]["lean_modules"] >= 13
    assert loaded["verification"]["lean_theorems"] >= 140
    empty_ver = metrics._verification_metrics(ROOT / "nonexistent_dir_for_test")
    assert empty_ver["lean_modules"] == 0 and empty_ver["bdd_items"] == 0 and empty_ver["model_nodes"] == 0


# ---------------------------------------------------------------------------
# pilot.py (100%)
# ---------------------------------------------------------------------------


def test_pilot_verify_snapshot_branches(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Missing files -> all metrics reported changed
    missing = pilot.verify_snapshot(tmp_path)
    assert set(missing) == {m.key for m in pilot.PILOT.metrics}

    # Matching digest for one synthetic metric, mismatched for another
    f1 = tmp_path / "a.txt"
    f1.write_text("hello", encoding="utf-8")
    good_digest = pilot.source_digest(tmp_path, ("a.txt",))
    snap = pilot.PilotSnapshot(
        checked_on="2026-12-29",
        source_root=".",
        source_commit="abc",
        metrics=(
            pilot.PilotMetric("good", "ok", 1, ("a.txt",), good_digest, "m", "l"),
            pilot.PilotMetric("bad", "drift", 2, ("a.txt",), "0" * 64, "m", "l"),
            pilot.PilotMetric("gone", "missing", 3, ("nope.txt",), "0" * 64, "m", "l"),
        ),
        limitations=(),
    )
    monkeypatch.setattr(pilot, "PILOT", snap)
    assert pilot.verify_snapshot(tmp_path) == ("bad", "gone")


# ---------------------------------------------------------------------------
# traces.py (100%) + dependency edges
# ---------------------------------------------------------------------------


def test_traces_new_dependency_edges_and_errors(tmp_path: Path) -> None:
    graph = traces.load_trace_graph(ROOT)
    edge_tuples = {(e.source, e.kind, e.target) for e in graph.edges}
    assert ("proof.p3", "requires", "proof.p1") in edge_tuples
    assert ("proof.l2", "requires", "proof.p4") in edge_tuples

    with pytest.raises(ValueError, match="привязками новизны"):
        traces._passport_labels([{"id": "result.unknown", "kind": "result"}])

    model = json.loads((ROOT / "specs/dissertation/model.json").read_text(encoding="utf-8"))
    # Duplicate node ID colliding with source ID
    dup_node = dict(model)
    dup_node["nodes"] = [*model["nodes"], {**model["nodes"][0], "id": "source:document.conclusion"}]
    bad_dir = tmp_path / "specs/dissertation"
    bad_dir.mkdir(parents=True)
    (bad_dir / "model.json").write_text(json.dumps(dup_node, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="Повторный идентификатор трассировки"):
        traces.load_trace_graph(tmp_path)

    # Duplicate metric ID colliding with existing node ID
    dup_metric = dict(model)
    dup_metric["metrics"] = [*model["metrics"], {**model["metrics"][0], "id": model["nodes"][0]["id"]}]
    (bad_dir / "model.json").write_text(json.dumps(dup_metric, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="Повторный идентификатор трассировки"):
        traces.load_trace_graph(tmp_path)


# ---------------------------------------------------------------------------
# layout.py
# ---------------------------------------------------------------------------


def test_layout_helpers_and_errors(tmp_path: Path) -> None:
    with patch.object(layout.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="fail")):
        with pytest.raises(ValueError, match="fail"):
            layout._evaluate(tmp_path, "a.typ", "1+1")
        with pytest.raises(ValueError, match="fail"):
            layout.render_figure_pages(tmp_path, "a.typ", {"figures": [{"page": 1}]}, tmp_path / "out")

    with pytest.raises(ValueError, match="внутри корня"):
        layout.query_document(tmp_path, "/etc/passwd")
    with pytest.raises(ValueError, match="внутри корня"):
        layout.query_document(tmp_path, "../escape.typ")

    assert layout.render_figure_pages(tmp_path, "a.typ", {"figures": []}, tmp_path / "out") == ()

    def fake_render(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        out_pattern = Path(cmd[-1])
        out_pattern.parent.mkdir(parents=True, exist_ok=True)
        (out_pattern.parent / "page-2.png").write_bytes(b"PNG")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with patch.object(layout.subprocess, "run", side_effect=fake_render):
        pages = layout.render_figure_pages(tmp_path, "a.typ", {"figures": [{"page": 2}]}, tmp_path / "out")
    assert [p.name for p in pages] == ["page-2.png"]

    assert layout.content_text({"func": "space"}) == " "
    assert layout.content_text([{"text": "A"}, {"func": "space"}, {"body": "B"}]) == "A B"
    assert layout.content_text(123) == ""
    assert layout.bibliography_entries({"headings": []}) == ()
    bib_layout = {
        "pages": 5,
        "headings": [
            {"level": 1, "page": 2, "body": "СПИСОК ЛИТЕРАТУРЫ"},
            {"level": 1, "page": 4, "body": "ПРИЛОЖЕНИЕ"},
        ],
        "enums": [
            {"page": 2, "children": [{"body": "One"}, {"body": "Two"}]},
            {"page": 4, "children": [{"body": "Ignored"}]},
        ],
    }
    assert layout.bibliography_entries(bib_layout) == ("One", "Two")

    # _passport_regions + _region_text + visible_passport
    xml_bbox = (
        '<html xmlns="http://www.w3.org/1999/xhtml"><body>'
        '<page><line><word yMin="10" yMax="20">Hello</word><word yMin="10" yMax="20">World</word></line>'
        '<line><word yMin="50" yMax="60">Outside</word></line></page>'
        "</body></html>"
    )
    meta_events = [
        {"value": {"thesis_dsl": "passport-boundary", "block": "goal-tasks"}, "location": {"page": 1, "y": "5pt"}},
        {"value": {"thesis_dsl": "passport", "block": "goal-tasks"}, "location": {"page": 1, "y": "30pt"}},
    ]
    vis_dir = tmp_path / "vis"
    vis_dir.mkdir()
    with (
        patch.object(layout, "_evaluate", return_value=meta_events),
        patch.object(layout, "_pdf_text", return_value="HelloWorld"),
        patch.object(layout.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout=xml_bbox, stderr="")),
    ):
        regions = layout._passport_regions(tmp_path, "disser.typ")
        assert len(regions) == 1
        vis = layout.visible_passport(tmp_path, "disser.typ", {"goal-tasks": "[Hello World]"}, vis_dir)
        assert vis == {"goal-tasks": True}

    with patch.object(layout, "_evaluate", return_value=[{"value": {"thesis_dsl": "passport", "block": "b"}, "location": {"page": 1, "y": "0pt"}}]):
        with pytest.raises(ValueError, match="Нет начальной границы"):
            layout._passport_regions(tmp_path, "disser.typ")

    with patch.object(layout, "_evaluate", return_value=[
        {"value": {"thesis_dsl": "passport-boundary", "block": "b"}, "location": {"page": 1, "y": "0pt"}},
        {"value": {"thesis_dsl": "passport-boundary", "block": "b"}, "location": {"page": 1, "y": "5pt"}},
    ]):
        with pytest.raises(ValueError, match="Вложенные начала"):
            layout._passport_regions(tmp_path, "disser.typ")

    with patch.object(layout, "_evaluate", return_value=[{"value": {"thesis_dsl": "passport-boundary", "block": "b"}, "location": {"page": 1, "y": "0pt"}}]):
        with pytest.raises(ValueError, match="Нет конечной границы"):
            layout._passport_regions(tmp_path, "disser.typ")


# ---------------------------------------------------------------------------
# rules_dsl.py (read-only tests via evaluate)
# ---------------------------------------------------------------------------


def test_rules_dsl_all_violation_branches(tmp_path: Path) -> None:
    svg_bad = tmp_path / "bad.svg"
    svg_bad.write_text('<svg viewBox="0 0 10 10"/>', encoding="utf-8")
    svg_corrupt = tmp_path / "corrupt.svg"
    svg_corrupt.write_text("<svg", encoding="utf-8")
    png_file = tmp_path / "fig.png"
    png_file.write_bytes(b"PNG")

    (tmp_path / "generated").mkdir()
    (tmp_path / "generated/stray.typ").write_text("stray", encoding="utf-8")

    ctx = {
        "root": tmp_path,
        "require_manifest": True,
        "manifest": {"files": {"old.typ": "0" * 64}, "protected": {"rules": "bad"}},
        "expected": {"gen.typ": b"abc"},
        "texts": {"a.typ": "При данной сверке получено 42%"},
        "numeric_sources": {"a.typ"},
        "model_nodes": [{"id": "study.x", "status": "план", "execution": "completed"}],
        "passport_blocks": {"goal-tasks": "CANON"},
        "require_passport": True,
        "visible_passport": {"dissertation": {"goal-tasks": False}},
        "bibliography_audit": {"entries": 1, "catalogue_entries": 2, "errors": ["err1"]},
        "bibliography_counts": [(1, 2)],
        "missing_abbreviations": ("FOO",),
        "document_stats": {"pages": 1, "figures": 0, "tables": 0},
        "layouts": {
            "dissertation": {
                "pages": 2,
                "figures": [{"kind": "image", "page": 1}],
                "metadata": [{"thesis_dsl": "passport", "block": "goal-tasks", "text": "WRONG"}],
                "refs": [{"target": "fig:missing"}],
            }
        },
        "geometry": [
            {
                "_directory": str(tmp_path),
                "figures": [
                    {"name": "f1", "width": 100, "height": 50, "padding": 5, "bounds": [0, 0, 100, 50], "svg": "bad.svg", "png": "fig.png"},
                    {"name": "f2", "width": 100, "height": 50, "padding": 5, "bounds": [{"box": [10, 10, 20, 20]}], "svg": "corrupt.svg", "png": "missing.png"},
                ],
            }
        ],
        "figure_pages": [png_file],
    }

    with patch.object(rules_dsl.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout="98x48+1+1 100 50", stderr="")):
        violations = rules_dsl.evaluate(ctx)
    rule_ids = {v.rule for v in violations}
    assert {
        "projection-drift",
        "protected-rules",
        "managed-files",
        "author-tone",
        "scientific-status",
        "passport-identity",
        "bibliography-coverage",
        "document-counters",
        "layout-coverage",
        "figure-geometry",
        "figure-page-geometry",
    } <= rule_ids

    with (
        patch.object(rules_dsl.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout="bad", stderr="")),
        pytest.raises(ValueError, match="Не получена ограничивающая рамка"),
    ):
        rules_dsl.png_padding(png_file)

    with patch.object(rules_dsl, "png_padding", side_effect=ValueError("convert failed")):
        v_png = rules_dsl.evaluate({"geometry": [{"_directory": str(tmp_path), "figures": [{"name": "f", "width": 10, "height": 10, "padding": 1, "bounds": [2, 2, 8, 8], "svg": "bad.svg", "png": "fig.png"}]}], "figure_pages": [png_file]}, selected=["figure-geometry", "figure-page-geometry"])
        assert any(v.rule == "figure-geometry" for v in v_png)
        assert any(v.rule == "figure-page-geometry" for v in v_png)


# ---------------------------------------------------------------------------
# __main__.py
# ---------------------------------------------------------------------------


def test_thesis_dsl_main_helpers_and_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "typst/parts/abbreviations.typ").parent.mkdir(parents=True)
    (tmp_path / "typst/parts/abbreviations.typ").write_text("DSL — язык\n", encoding="utf-8")
    (tmp_path / "typst/parts/a.typ").write_text("Привет\n", encoding="utf-8")
    (tmp_path / "typst/autoref").mkdir(parents=True)
    (tmp_path / "typst/autoref/b.typ").write_text("Авто\n", encoding="utf-8")
    (tmp_path / "typst/stats.json").write_text(json.dumps({"pages": 1, "figures": 0, "tables": 0, "sources": 1}), encoding="utf-8")
    (tmp_path / "specs/dissertation").mkdir(parents=True)
    (tmp_path / "specs/dissertation/model.json").write_text(json.dumps({"nodes": []}), encoding="utf-8")
    geo_dir = tmp_path / "generated/figures/p"
    geo_dir.mkdir(parents=True)
    (geo_dir / "geometry.json").write_text(json.dumps({"figures": []}), encoding="utf-8")

    assert set(dsl_main._source_texts(tmp_path)) == {"typst/parts/a.typ", "typst/autoref/b.typ"}
    assert len(dsl_main._geometry(tmp_path)) == 1
    assert dsl_main._manifest_path("all") == "generated/manifest.json"
    assert dsl_main._manifest_path("dissertation") == "generated/manifest-dissertation.json"
    assert dsl_main._read_manifest(tmp_path, "generated/missing.json") == {}

    fake_layout = {
        "pages": 3,
        "headings": [{"level": 1, "page": 3, "body": "СПИСОК ЛИТЕРАТУРЫ"}, {"level": 1, "page": 1, "body": "ВВЕДЕНИЕ"}],
        "enums": [],
        "metadata": [{"thesis_dsl": "citation", "ids": ["s1"]}],
    }
    with patch.object(dsl_main.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout="ВВЕДЕНИЕ\nXYZ XYZ XYZ\n", stderr="")):
        missing = dsl_main._abbreviations(tmp_path, tmp_path / "doc.pdf", fake_layout)
    assert "XYZ" in missing

    audit = dsl_main._bibliography_audit(fake_layout, {})
    assert audit["citation_calls"] == 1 and audit["cited_entries"] == 1

    with (
        patch.object(dsl_main, "query_document", return_value=fake_layout),
        patch.object(dsl_main, "visible_passport", return_value={}),
        patch.object(dsl_main, "render_figure_pages", return_value=()),
        patch.object(dsl_main, "_abbreviations", return_value=()),
    ):
        ctx, extra = dsl_main._document_context(tmp_path, "dissertation", tmp_path / "tmp")
    assert "dissertation" in ctx["layouts"] and not extra

    with patch.object(dsl_main, "query_document", side_effect=ValueError("no typst")):
        _, extra_err = dsl_main._document_context(tmp_path, "dissertation", tmp_path / "tmp")
    assert extra_err and extra_err[0].rule == "typst-layout"

    def fake_gen(root: Path, stage: Path, slides: bool = False) -> tuple[str, ...]:
        out = stage / "generated/x.typ"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("ok", encoding="utf-8")
        return ("generated/x.typ",)

    with (
        patch.object(dsl_main, "generate_outputs", side_effect=fake_gen),
        patch.object(dsl_main, "create_manifest", return_value={"files": {}, "protected": {"rules": "h"}}),
        patch.object(dsl_main, "_document_context", return_value=({"layouts": {}, "figure_pages": []}, [])),
        patch.object(dsl_main, "evaluate", return_value=()),
    ):
        rep = dsl_main.run(tmp_path, "dissertation", apply=True, accept_rules=True)
    assert rep["mode"] == "apply" and rep["violation_count"] == 0

    with (
        patch.object(dsl_main, "run", return_value={"violation_count": 0, "violations": []}),
    ):
        assert dsl_main.main(["--check", "--target", "dissertation"]) == 0
    assert json.loads(capsys.readouterr().out)["violation_count"] == 0

    with patch.object(dsl_main, "run", return_value={"violation_count": 1, "violations": [{}]}):
        assert dsl_main.main(["--check"]) == 1


# ---------------------------------------------------------------------------
# docx.py, generation.py, citations.py
# ---------------------------------------------------------------------------


def test_docx_helpers_and_prepare(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="внутри корня"):
        docx.compiler_references(tmp_path, "../out.typ")

    with (
        patch.object(docx.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="err")),
        pytest.raises(ValueError, match="Не получены номера ссылок"),
    ):
        docx.compiler_references(tmp_path, "typst/disser.typ")

    def fake_refs(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "pdftotext":
            return subprocess.CompletedProcess(cmd, 0, stdout="DSLREF fig:a 1.1 ENDREF\nDSLFULL fig:a Рисунок 1.1 ENDFULL\n", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with patch.object(docx.subprocess, "run", side_effect=fake_refs):
        refs = docx.compiler_references(tmp_path, "typst/disser.typ")
    assert refs == {"fig:a": {"number": "1.1", "default": "Рисунок 1.1"}}

    assert docx._number(1.234, 2) == "1,23"
    assert docx._number(5.0) == "5"
    with pytest.raises(ValueError, match="конечное число"):
        docx._number(float("nan"))
    with pytest.raises(ValueError, match="digits"):
        docx._number(1.2, 20)

    ctx = docx.projection_context(ROOT)
    assert ctx["metrics"]
    assert docx.expression_value("str(calc.floor(3.9))", ctx) == "3"
    with pytest.raises(ValueError, match="Неподдержанный"):
        docx.expression_value("foo(1)", ctx)

    stage = tmp_path / "stage"
    with patch.object(docx, "compiler_references", return_value=refs):
        built_ctx = docx.prepare_tree(ROOT, stage)
    assert built_ctx["root"] == stage.resolve()

    with patch.object(docx, "build_documents") as b_mock:
        monkeypatch_argv = ["docx", "--root", str(ROOT), "--output-dir", str(tmp_path / "out")]
        with patch.object(sys, "argv", monkeypatch_argv):
            docx.main()
        b_mock.assert_called_once()


def test_generation_and_citations_edge_cases(tmp_path: Path) -> None:
    assert generation.managed_path("../escape.typ") is False
    assert generation.managed_path("typst/parts/introduction.typ") is False
    assert generation.managed_path("presentation/assets/a.svg") is True
    assert generation.managed_path("presentation/assets/a.txt") is False

    stage = tmp_path / "stage"
    root = tmp_path / "root"
    (stage / "generated").mkdir(parents=True)
    (stage / "generated/a.typ").write_text("new", encoding="utf-8")
    root.mkdir()
    generation.apply_outputs(root, stage, ("generated/a.typ",))
    assert (root / "generated/a.typ").read_text(encoding="utf-8") == "new"

    dup = (citations.BIBLIOGRAPHY[0], citations.BIBLIOGRAPHY[0])
    with pytest.raises(ValueError):
        citations.render_bibliography(dup)
    with pytest.raises(ValueError):
        citations.render_citation_helpers(dup)
    errors = citations.validate_citation_metadata(citations.BIBLIOGRAPHY, ["not-a-dict"])
    assert any(err.startswith("missing-bibliography-anchor:") for err in errors)

    fake_root = tmp_path / "cite_root"
    (fake_root / "typst/parts").mkdir(parents=True)
    (fake_root / "typst/parts/p.typ").write_text("= Heading\nText\n", encoding="utf-8")
    planned = citations.plan_citation_files(fake_root, (), citations.BIBLIOGRAPHY[:1])
    assert "typst/parts/bibliography.typ" in planned and "generated/citations.typ" in planned


def test_thesis_dsl_remaining_lines_100_percent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.thesis_dsl import illustrations, illustrations_data

    # --- build.py:49 + __main__.py:194 ---
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for mod_name in ("tools.thesis_dsl.build", "tools.thesis_dsl"):
            monkeypatch.setattr(sys, "argv", [mod_name, "--help"])
            with pytest.raises(SystemExit):
                runpy.run_module(mod_name, run_name="__main__")

    # --- __main__.py lines 94-95, 115-116, 162, 184, 187-188 ---
    ctx_none, extra_none = dsl_main._document_context(tmp_path, "none", tmp_path / "t")
    assert ctx_none["texts"] == {} and extra_none == []

    (tmp_path / "typst/parts").mkdir(parents=True, exist_ok=True)
    (tmp_path / "typst/stats.json").write_text(json.dumps({"pages": 1, "figures": 0, "tables": 0, "sources": 0}), encoding="utf-8")
    fake_layout = {"pages": 1, "headings": [], "enums": [], "metadata": []}
    with (
        patch.object(dsl_main, "query_document", return_value=fake_layout),
        patch.object(dsl_main, "visible_passport", return_value={}),
        patch.object(dsl_main, "render_figure_pages", return_value=()),
        patch.object(dsl_main, "_abbreviations", side_effect=ValueError("abbr err")),
    ):
        _, extra_abbr = dsl_main._document_context(tmp_path, "dissertation", tmp_path / "t")
    assert any(v.source == "abbreviations" for v in extra_abbr)

    gen_dir = tmp_path / "generated"
    gen_dir.mkdir(exist_ok=True)
    (gen_dir / "manifest-dissertation.json").write_text(json.dumps({"files": {}, "protected": {"rules": "bad"}}), encoding="utf-8")
    prot_viol = (rules_dsl.Violation("protected-rules", "r", "m"),)

    def fake_gen_out(root: Path, stage: Path, slides: bool = False) -> tuple[str, ...]:
        out = stage / "generated/x.typ"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("ok", encoding="utf-8")
        return ("generated/x.typ",)

    with (
        patch.object(dsl_main, "generate_outputs", side_effect=fake_gen_out),
        patch.object(dsl_main, "create_manifest", return_value={"files": {}, "protected": {"rules": "h"}}),
        patch.object(dsl_main, "evaluate", return_value=prot_viol),
    ):
        prot_rep = dsl_main.run(tmp_path, "dissertation", apply=True, accept_rules=False)
    assert prot_rep["violation_count"] == 1

    with pytest.raises(SystemExit):
        dsl_main.main(["--check", "--accept-rules"])
    with patch.object(dsl_main, "run", side_effect=ValueError("boom")):
        assert dsl_main.main(["--check"]) == 1

    # --- citations.py:387 ---
    cite2 = tmp_path / "cite2"
    (cite2 / "typst/parts/section1").mkdir(parents=True)
    rel_import = '#import "../../../generated/citations.typ": source-cite\n'
    (cite2 / "typst/parts/section1/s.typ").write_text(f"= Title\n{rel_import}Anchor text\n", encoding="utf-8")
    entry0 = citations.BIBLIOGRAPHY[0]
    binding = citations.Binding(entry0.source_id, "typst/parts/section1/s.typ", "Anchor text", "r", "high")
    planned2 = citations.plan_citation_files(cite2, (binding,), (entry0,))
    assert planned2["typst/parts/section1/s.typ"].count(rel_import) == 1

    # --- generation.py lines 166-167, 169, 196 ---
    with (
        patch("tools.thesis_dsl.illustrations.render_illustrations") as mock_ill,
        patch.object(generation.subprocess, "run") as mock_sub,
    ):
        gen_paths = generation.generate_outputs(ROOT, tmp_path / "gen_full", figures=True, slides=True)
        assert gen_paths
        mock_ill.assert_called_once()
        mock_sub.assert_called_once()

    root_dir = tmp_path / "root_sym"
    stage_dir = tmp_path / "stage_sym"
    outside_dir = tmp_path / "outside_sym"
    (stage_dir / "generated").mkdir(parents=True)
    (stage_dir / "generated/a.typ").write_text("x", encoding="utf-8")
    (root_dir / "generated").mkdir(parents=True)
    outside_dir.mkdir()
    (root_dir / "generated/a.typ").symlink_to(outside_dir / "a.typ")
    with (
        patch.object(Path, "is_symlink", return_value=False),
        pytest.raises(ValueError, match="выводит за корень"),
    ):
        generation.apply_outputs(root_dir, stage_dir, ("generated/a.typ",))

    # --- illustrations.py lines 77, 102, 111, 120, 128, 132, 510 ---
    Row = illustrations_data.ChartRow
    Panel = illustrations_data.Panel
    Chart = illustrations_data.Chart
    with pytest.raises(ValueError, match="имя и заголовок"):
        illustrations.validate_illustration(Chart("", "", ()))
    with pytest.raises(ValueError, match="Неизвестный вид"):
        illustrations.validate_illustration(Chart("n", "t", (Panel("p", "bogus", (Row("r", (1,)),)),)))
    with pytest.raises(ValueError, match="Число столбцов"):
        illustrations.validate_illustration(Chart("n", "t", (Panel("p", "heatmap", (Row("r", (1,)),), columns=("c1", "c2")),)))
    with pytest.raises(ValueError, match="Число координат"):
        illustrations.validate_illustration(Chart("n", "t", (Panel("p", "bar", (Row("r", (1, 2)),)),)))
    with pytest.raises(ValueError, match="Число успехов"):
        illustrations.validate_illustration(Chart("n", "t", (Panel("p", "heatmap", (Row("r", (9,)),), columns=("c1",)),)))
    with pytest.raises(ValueError, match="статус обоснования"):
        illustrations.validate_illustration(Chart("n", "t", (Panel("p", "evidence", (Row("r", (9,)),), columns=("c1",)),)))
    parts: list[str] = []
    illustrations._bars(parts, Panel("p", "interval", (Row("r", (50, 40, 60)),), unit="%"), illustrations_data.PROFILES[0], 20)
    assert any("50 %" in part for part in parts)

    # --- rules_dsl.py lines 48, 72, 86, 105, 148, 187 ---
    monkeypatch.setitem(rules_dsl.REGISTRY, "dummy_bad", lambda _ctx: ["not-a-violation"])
    try:
        with pytest.raises(ValueError, match="Некорректная запись"):
            rules_dsl.evaluate({}, selected=["dummy_bad"])
    finally:
        rules_dsl.REGISTRY.pop("dummy_bad", None)
    assert rules_dsl.evaluate({"root": tmp_path, "require_manifest": True, "manifest": {}}, selected=["protected-rules"])
    assert rules_dsl.evaluate({"root": tmp_path, "expected": {}}, selected=["managed-files"]) == ()
    assert rules_dsl.evaluate({"texts": {"other.typ": "42%"}, "numeric_sources": {"a.typ"}}, selected=["numeric-literals"]) == ()
    assert rules_dsl.evaluate({"uncited_sources": ("s1",)}, selected=["layout-coverage"])
    assert rules_dsl.evaluate({"layouts": {"dissertation": {"metadata": ["str", {"thesis_dsl": "other"}]}}}, selected=["passport-identity"]) == ()

    # --- docx.py 40 lines ---
    def incomplete_refs(cmd: list[str], **_kw: object) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "pdftotext":
            return subprocess.CompletedProcess(cmd, 0, stdout="DSLREF fig:a 1.1 ENDREF\n", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with (
        patch.object(docx.subprocess, "run", side_effect=incomplete_refs),
        pytest.raises(ValueError, match="Неполная карта ссылок"),
    ):
        docx.compiler_references(tmp_path, "typst/disser.typ")

    with (
        patch.object(docx, "_education_projection", return_value=("bad", "")),
        pytest.raises(ValueError, match="Неизвестный формат проекции"),
    ):
        docx.projection_context(ROOT)

    ctx = docx.projection_context(ROOT)
    for expr in ("calc.ceil(1)", '"a".upper()', '"a" - 1', "[1]", "1 / 0"):
        with pytest.raises(ValueError):
            docx.expression_value(expr, ctx)
    with pytest.raises(ValueError, match="Незакрытое выражение"):
        docx._group_end('("unclosed)', 0)
    with pytest.raises(ValueError, match="Неизвестные аргументы helper"):
        docx._arguments("a + b")
    for name, arg in [("metric", '"a", "b"'), ("metric", '"nope"'), ("unknown_h", '""')]:
        with pytest.raises(ValueError):
            docx._helper(name, arg, ctx)
    with pytest.raises(ValueError, match="Незакрытый пример DOCX"):
        docx._protected_end("`unclosed", 0)
    for bad_txt in ('#import "bad.typ": x\n', "#let bad = 1\n", "#plural(bad)\n"):
        with pytest.raises(ValueError):
            docx.project_text(bad_txt, ctx)

    # prepare_tree error branches (370, 378, 383, 388-389)
    fake_docx_root = tmp_path / "docx_err"
    (fake_docx_root / "typst/parts").mkdir(parents=True)
    (fake_docx_root / "typst/autoref").mkdir(parents=True)
    (fake_docx_root / "generated").mkdir(parents=True)
    (fake_docx_root / "generated/loyalty.typ").write_text("not a table\n", encoding="utf-8")
    p_typ = fake_docx_root / "typst/parts/p.typ"
    with patch.object(docx, "projection_context", side_effect=lambda r: {**ctx, "root": Path(r).resolve()}):
        for content, msg in [
            ('#include "../../../escape.typ"\n', "вне корня"),
            ('{ include "bad.typ" }\n', "встроенное включение"),
            ('{ include "../../generated/loyalty.typ" }\n', "статической таблицей"),
            ("#let bad = 1\n", "Неизвестное объявление"),
        ]:
            p_typ.write_text(content, encoding="utf-8")
            with pytest.raises(ValueError, match=msg):
                docx.prepare_tree(fake_docx_root, tmp_path / ("stage_" + msg[:4]))

    # build_documents (395-415) & __main__ (428)
    def fake_prepare(_root: Path, stage: Path) -> dict:
        (Path(stage) / "typst").mkdir(parents=True, exist_ok=True)
        return dict(ctx)

    def fake_build_docx(entry: Path, out: Path, figures: Path, *, root: Path, rewrite: object) -> None:
        rewrite("Привет\n")  # type: ignore[operator]

    with (
        patch.object(docx, "prepare_tree", side_effect=fake_prepare),
        patch.object(docx, "compiler_references", return_value={}),
        patch("tools.pandoc_preprocess.build_docx", side_effect=fake_build_docx) as bdmock,
    ):
        docx.build_documents(tmp_path / "r", tmp_path / "docx_out")
        assert bdmock.call_count == 2

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        monkeypatch.setattr(sys, "argv", ["docx.py", "--help"])
        with pytest.raises(SystemExit):
            runpy.run_module("tools.thesis_dsl.docx", run_name="__main__")
