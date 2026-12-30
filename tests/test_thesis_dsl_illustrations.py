"""Оракулы типизированного реестра и двух графических проекций."""

import json
import xml.etree.ElementTree as ET
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from tools.thesis_dsl import illustrations as figures

ROOT = Path(__file__).resolve().parents[1]


def test_registry_covers_every_existing_figure_source():
    names = {item.name for item in figures.ILLUSTRATIONS}
    old_sources = {path.stem for path in (ROOT / "typst/figures").glob("*.typ")} - {
        "style"
    }
    assert names == old_sources | {"platform-architecture"}
    assert len(names) == len(figures.ILLUSTRATIONS)


def test_nodes_and_profiles_are_frozen():
    node = figures.Node("rule", "Правило", "Предметный смысл")
    with pytest.raises(FrozenInstanceError):
        node.title = "замена"
    with pytest.raises(FrozenInstanceError):
        figures.PROFILES[0].padding = 0


def test_unknown_edge_is_rejected():
    diagram = figures.Diagram(
        "broken",
        "Проверка",
        (figures.Layer("one", "Слой", (figures.Node("a", "A"),)),),
        (figures.Edge("a", "missing"),),
    )
    with pytest.raises(ValueError, match="missing"):
        figures.validate_illustration(diagram)


def test_duplicate_node_ids_are_rejected():
    duplicate = figures.Node("a", "А")
    diagram = figures.Diagram(
        "broken", "Проверка", (figures.Layer("one", "Слой", (duplicate, duplicate)),)
    )
    with pytest.raises(ValueError, match="a"):
        figures.validate_illustration(diagram)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_chart_values_are_rejected(value):
    chart = figures.Chart(
        "broken",
        "Проверка",
        (figures.Panel("Шкала", "bar", (figures.ChartRow("A", (value,)),)),),
    )
    with pytest.raises(ValueError):
        figures.validate_illustration(chart)


@pytest.mark.parametrize(
    "kind,values,unit",
    [
        ("bar", (-1,), "%"),
        ("bar", (101,), "%"),
        ("range", (90, 10), "%"),
        ("interval", (60, 70, 80), "%"),
        ("stacked", (0.5, -0.2), ""),
    ],
)
def test_chart_values_respect_declared_axes(kind, values, unit):
    chart = figures.Chart(
        "broken",
        "Проверка",
        (figures.Panel("Шкала", kind, (figures.ChartRow("A", values),), unit=unit),),
    )
    with pytest.raises(ValueError):
        figures.validate_illustration(chart)


@pytest.mark.parametrize("profile", figures.PROFILES)
def test_two_profiles_keep_labels_and_internal_margins(profile):
    diagram = next(item for item in figures.ILLUSTRATIONS if item.name == "model-m")
    svg = ET.fromstring(figures.render_svg(diagram, profile))
    width, height = map(float, svg.attrib["viewBox"].split()[2:])
    labels = "".join(svg.itertext())
    assert "K" in labels and "Amb" in labels and "Pη" in labels and "Sη" in labels
    assert svg.attrib["data-profile"] == profile.name
    assert width == profile.width
    for element in svg.iter():
        if "data-bounds" not in element.attrib:
            continue
        x, y, box_width, box_height = map(float, element.attrib["data-bounds"].split())
        assert x >= profile.padding - 0.01, (element.tag, element.attrib)
        assert y >= profile.padding - 0.01, (element.tag, element.attrib)
        assert x + box_width <= width - profile.padding + 0.01
        assert y + box_height <= height - profile.padding + 0.01


def test_profiles_reflow_instead_of_cropping():
    diagram = next(
        item for item in figures.ILLUSTRATIONS if item.name == "agent-architecture"
    )
    outputs = [
        ET.fromstring(figures.render_svg(diagram, profile))
        for profile in figures.PROFILES
    ]
    assert outputs[0].attrib["viewBox"] != outputs[1].attrib["viewBox"]
    assert len(list(outputs[0].iter())) != len(list(outputs[1].iter()))


def test_long_words_do_not_leave_one_letter_on_a_line():
    lines = figures._wrap("Концепты", 86, 16)
    assert all(len(line.rstrip("-")) >= 3 for line in lines)
    assert "".join(line.replace("-", "") for line in lines) == "Концепты"


def test_chart_legacy_values_match_declared_source():
    chart = next(
        item for item in figures.ILLUSTRATIONS if item.name == "agent-pr-acceptance"
    )
    assert [row.values[0] for row in chart.panels[0].rows] == [
        76.8,
        65.3,
        52.5,
        51.4,
        48.9,
        38.2,
    ]
    assert chart.sources == ("typst/figures/agent-pr-acceptance.typ",)


def test_reviewed_timeline_and_grammar_control_are_explicit():
    registry = {item.name: item for item in figures.ILLUSTRATIONS}
    events = registry["approaches-timeline"].panels[0].rows
    assert any("Ward" in row.label and row.values[0] == 1994 for row in events)
    assert any("Дмитриев" in row.label and row.values[0] == 2005 for row in events)
    assert all(row.values[0] != 2004 for row in events)
    svg = ET.fromstring(
        figures.render_svg(registry["llm-approaches"], figures.PROFILES[0])
    )
    labels = "".join(svg.itertext()).replace("-", "").lower()
    assert "декодирование" in labels and "валидатор" in labels


def test_linearb_categories_and_trace_directions_are_not_conflated():
    registry = {item.name: item for item in figures.ILLUSTRATIONS}
    assert "с ИИ ×4,6; агенты ×5,3" in registry["bottleneck-shift"].note
    tree = ET.fromstring(
        figures.render_svg(registry["bottleneck-shift"], figures.PROFILES[0])
    )
    labels = "".join(tree.itertext())
    assert "4,6" in labels and "5,3" in labels
    edges = {
        (edge.source, edge.target, edge.label) for edge in registry["model-m"].edges
    }
    assert edges == {
        ("process", "domain", "Φ_D"),
        ("syntax", "process", "Φ_P"),
        ("artifacts", "syntax", "Φ_S"),
    }


def test_renderer_does_not_use_previous_svg():
    source = (ROOT / "tools/thesis_dsl/illustrations.py").read_text()
    assert ".read_text(" not in source
    assert "Times New Roman" in source


def test_resolved_registry_uses_passport_graph_and_live_metrics():
    from tools.thesis_dsl.metrics import load_metrics
    from tools.thesis_dsl.passport import PASSPORT

    registry = {item.name: item for item in figures.build_registry(ROOT)}
    metrics = load_metrics(ROOT)
    diagram = registry["research-structure"]
    nodes = {node.id: node for layer in diagram.layers for node in layer.nodes}
    for item in (PASSPORT.goal, *PASSPORT.tasks, *PASSPORT.positions):
        assert item.text.startswith(nodes[item.id].text.rstrip("…"))
    assert {"proof.l1", "proof.l2", "proof.l3"} <= nodes.keys()
    chart = registry["exp-results"]
    assert chart.panels[1].rows[-1].values == (
        metrics["compactness"]["conditions"]["K_C_dsl"]["compact_median"],
    )
    assert chart.panels[1].rows[-1].values == (84.0,)
    assert chart.panels[0].rows[-1].values[0] == 97.5
    assert "15/40; 38/40; 39/40" in chart.note


def test_all_resolved_labels_remain_within_both_profiles():
    for item in figures.build_registry(ROOT):
        for profile in figures.PROFILES:
            tree = ET.fromstring(figures.render_svg(item, profile))
            width, height = map(float, tree.attrib["viewBox"].split()[2:])
            for element in tree.iter():
                if "data-bounds" not in element.attrib:
                    continue
                x, y, box_width, box_height = map(
                    float, element.attrib["data-bounds"].split()
                )
                assert x >= profile.padding - 0.01, item.name
                assert y >= profile.padding - 0.01, item.name
                assert x + box_width <= width - profile.padding + 0.01, item.name
                assert y + box_height <= height - profile.padding + 0.01, item.name


def test_every_profile_fits_a_page_without_scaling_a_tall_canvas():
    for item in figures.build_registry(ROOT):
        for profile in figures.PROFILES:
            tree = ET.fromstring(figures.render_svg(item, profile))
            width, height = map(float, tree.attrib["viewBox"].split()[2:])
            maximum = 0.75 if item.name == "co-design" else 1.05
            assert height / width <= maximum, (profile.name, item.name, height / width)


def test_visible_captions_end_without_automatic_ellipsis():
    for item in figures.build_registry(ROOT):
        for profile in figures.PROFILES:
            tree = ET.fromstring(figures.render_svg(item, profile))
            assert "…" not in "".join(tree.itertext()), (item.name, profile.name)


def test_render_outputs_vector_png_and_explicit_geometry(tmp_path):
    outputs = figures.render_illustrations(ROOT, tmp_path)
    assert len(outputs) == 114
    for profile in figures.PROFILES:
        directory = tmp_path / profile.name
        geometry = json.loads((directory / "geometry.json").read_text())
        assert geometry["measurement"] == "layout_bounds_conservative_text_estimate"
        assert len(geometry["figures"]) == 28
        assert (directory / "model-m.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        assert 'baseline-shift="sub"' in (directory / "model-m.svg").read_text()
