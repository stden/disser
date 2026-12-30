"""Тесты неизменности защищённых данных, эталонов, нумерации в PDF и гипотез H1–H12."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiment"
for path in (ROOT, EXPERIMENT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import adsl  # noqa: E402
import adsl_k  # noqa: E402
import adsl_k_text  # noqa: E402
from evaluate import compare  # noqa: E402
from tasks import TASKS  # noqa: E402
from tasks_k import TASKS_K  # noqa: E402

from tools.thesis_dsl.traces import load_trace_graph  # noqa: E402


def _normalize(frame: pd.DataFrame, columns: list[str], sort_rows: bool) -> pd.DataFrame:
    subset = frame[columns].reset_index(drop=True)
    if not sort_rows:
        return subset.sort_values(columns, kind="mergesort").reset_index(drop=True)
    return subset


def test_defense_protected_sha256_manifest_intact() -> None:
    manifest = ROOT / "docs/progress/defense-protected-2026-11-14.sha256"
    lines = [line.strip() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) == 41

    for line in lines:
        expected_digest, relative_path = line.split("  ", maxsplit=1)
        target = ROOT / relative_path
        assert target.is_file(), f"Отсутствует защищённый файл: {relative_path}"
        actual_digest = hashlib.sha256(target.read_bytes()).hexdigest()
        assert actual_digest == expected_digest, f"Нарушена контрольная сумма SHA-256: {relative_path}"


def test_reference_programs_pass_and_match_oracles_on_sample_and_holdout() -> None:
    datasets = {
        split: (
            pd.read_csv(EXPERIMENT / "data" / split / "accidents.csv"),
            pd.read_csv(EXPERIMENT / "data" / split / "population.csv"),
        )
        for split in ("sample", "holdout")
    }

    assert len(TASKS) == 12
    for task in TASKS:
        program = json.loads((EXPERIMENT / "reference_programs" / f"{task.id}.json").read_text(encoding="utf-8"))
        assert adsl.check(program) == [], f"Ошибки проверки эталона {task.id}"
        for split, (acc, pop) in datasets.items():
            ref = _normalize(task.reference(acc, pop), list(task.columns), task.sort)
            got = adsl.run(program, acc, pop)
            assert compare(task, ref, got) == "pass", f"Эталон {task.id} не совпал на {split}"

    assert len(TASKS_K) == 10
    for task in TASKS_K:
        program = json.loads((EXPERIMENT / "reference_programs_k" / f"{task.id}.json").read_text(encoding="utf-8"))
        assert adsl_k.check(program) == [], f"Ошибки проверки эталона {task.id}"
        roundtripped = adsl_k_text.parse_program(adsl_k_text.format_program(program))
        assert adsl_k.check(roundtripped) == [], f"Ошибки после текстового roundtrip {task.id}"
        for split, (acc, pop) in datasets.items():
            ref = _normalize(task.reference(acc, pop), list(task.columns), task.sort)
            got_json = adsl_k.run(program, acc, pop)
            got_text = adsl_k.run(roundtripped, acc, pop)
            assert compare(task, ref, got_json) == "pass", f"Эталон {task.id} (JSON) не совпал на {split}"
            assert compare(task, ref, got_text) == "pass", f"Эталон {task.id} (текст) не совпал на {split}"


def test_cross_chapter_figure_references_script_passes() -> None:
    if shutil.which("typst") is None or shutil.which("pdftotext") is None:
        return
    proc = subprocess.run(
        ["sh", "tools/test_figure_references.sh"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"test_figure_references.sh failed:\n{proc.stdout}\n{proc.stderr}"


def test_preregistered_hypotheses_h1_to_h12_and_planned_studies_invariant() -> None:
    readme_text = (EXPERIMENT / "README.md").read_text(encoding="utf-8")
    eval_text = (ROOT / "typst/parts/section4/04-evaluation.typ").read_text(encoding="utf-8")
    model = json.loads((ROOT / "specs/dissertation/model.json").read_text(encoding="utf-8"))

    for idx in range(1, 13):
        assert f"H{idx}" in readme_text, f"В experiment/README.md отсутствует гипотеза H{idx}"
    for idx in range(6, 13):
        assert f"H{idx}" in eval_text, f"В 04-evaluation.typ отсутствует гипотеза H{idx}"

    assert "<tab:future-hypotheses>" in eval_text
    assert "@tab:future-hypotheses" in eval_text
    assert "экспериментальные результаты по гипотезам H6–H12 не получены" in eval_text

    planned_studies = [
        node for node in model["nodes"]
        if node.get("kind") == "study" and node.get("execution") == "not_run"
    ]
    planned_ids = {node["id"] for node in planned_studies}
    assert {
        "study.full_glossary",
        "study.direct_text_dsl",
        "study.ambiguity_and_transfer",
        "study.projects",
        "study.people",
    }.issubset(planned_ids)

    metric_study_refs = {metric.get("study_ref") for metric in model["metrics"] if "study_ref" in metric}
    for node in planned_studies:
        assert node["status"] == "план", f"Узел {node['id']} должен иметь статус план"
        assert not node.get("metric_refs"), f"План {node['id']} не должен ссылаться на измеренные метрики"
        assert node["id"] not in metric_study_refs, f"Метрика не должна ссылаться на невыполненный {node['id']}"
        anchor = node.get("anchor")
        if anchor:
            assert any(
                anchor in (ROOT / model["sources"][src]["path"]).read_text(encoding="utf-8")
                for src in node["source_refs"]
            ), f"Не найден якорь для {node['id']}: {anchor}"

    graph = load_trace_graph(ROOT)
    node_ids = {node.id for node in graph.nodes}
    assert planned_ids.issubset(node_ids)
    assert all(edge.source in node_ids and edge.target in node_ids for edge in graph.edges)
