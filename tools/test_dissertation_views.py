"""Проверки целостности декларативной карты на изолированных источниках."""

import json
import subprocess
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).with_name("dissertation_views.py")


@pytest.fixture
def model_root(tmp_path):
    (tmp_path / "facts.json").write_text('{"a/b": {"~value": [7]}}', encoding="utf-8")
    model = {
        "schema_version": 1,
        "scope": "Проверочная карта",
        "statuses": dict.fromkeys(["доказано", "измерено", "пилот", "предложено", "план"], "Описание"),
        "sources": {"facts": {"path": "facts.json"}},
        "nodes": [{
            "id": "study.done", "kind": "study", "title": "Выполненное измерение",
            "status": "измерено", "execution": "completed", "mode": "historical_runs",
            "source_refs": ["facts"], "metric_refs": ["metric.value"],
        }],
        "metrics": [{
            "id": "metric.value", "title": "Значение", "source_ref": "facts",
            "pointer": "/a~1b/~0value/0", "unit": "единицы", "study_ref": "study.done",
        }],
    }
    return tmp_path, model


def run_views(root, model, *options):
    model_path = root / "model.json"
    model_path.write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--model", str(model_path),
         "--output", str(root / "generated"), *options],
        capture_output=True, text=True, check=False,
    )


def test_resolves_source_value_without_copy_in_model(model_root):
    root, model = model_root
    result = run_views(root, model)
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "generated" / "dissertation.json").read_text())
    assert data["metrics"][0]["value"] == 7
    assert data["metrics"][0]["pointer"] == "/a~1b/~0value/0"
    assert "value" not in model["metrics"][0]
    assert "study.done" in (root / "generated" / "overview.md").read_text()


@pytest.mark.parametrize("fault,message", [
    ("duplicate", "duplicate ID"),
    ("reference", "unknown reference"),
    ("source", "missing source"),
    ("escape", "outside repository"),
    ("pointer", "unresolved JSON Pointer"),
    ("status", "requires evidence status"),
    ("future", "not_run study requires"),
    ("proof", "proof requires assumptions"),
    ("metric_future", "metric requires completed study"),
    ("metric_kind", "metric requires completed study"),
    ("status_vocabulary", "status vocabulary mismatch"),
])
def test_rejects_broken_evidence(model_root, fault, message):
    root, model = model_root
    match fault:
        case "duplicate":
            model["nodes"].append(dict(model["nodes"][0]))
        case "reference":
            model["nodes"][0]["metric_refs"] = ["metric.absent"]
        case "source":
            model["sources"]["facts"]["path"] = "absent.json"
        case "escape":
            model["sources"]["facts"]["path"] = "../outside.json"
        case "pointer":
            model["metrics"][0]["pointer"] = "/absent"
        case "status":
            del model["nodes"][0]["status"]
        case "future":
            model["nodes"][0]["execution"] = "not_run"
        case "proof":
            model["nodes"][0].update(kind="proposition", status="доказано")
        case "metric_future":
            model["nodes"].append({
                "id": "study.future", "kind": "study", "title": "Будущий контроль",
                "status": "план", "execution": "not_run", "source_refs": ["facts"],
            })
            model["metrics"][0]["study_ref"] = "study.future"
        case "metric_kind":
            model["metrics"][0]["study_ref"] = "metric.value"
        case "status_vocabulary":
            del model["statuses"]["план"]
    result = run_views(root, model)
    assert result.returncode != 0
    assert message in result.stderr
    assert not (root / "generated").exists()


def test_check_detects_changed_metric_without_overwriting_view(model_root):
    root, model = model_root
    result = run_views(root, model)
    assert result.returncode == 0, result.stderr
    (root / "facts.json").write_text('{"a/b": {"~value": [8]}}', encoding="utf-8")
    checked = run_views(root, model, "--check")
    assert checked.returncode != 0
    assert "stale generated view" in checked.stderr
    data = json.loads((root / "generated" / "dissertation.json").read_text())
    assert data["metrics"][0]["value"] == 7
