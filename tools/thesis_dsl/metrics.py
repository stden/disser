"""Чтение и расчёт исторических показателей без записи результатов."""

import importlib
import json
from pathlib import Path
import sys


EXPERIMENT_CODE = Path(__file__).resolve().parents[2] / "experiment"
CONFIDENCE_PERCENT = 95


def _analysis_modules():
    """Существующие скрипты импортируют соседей как модули верхнего уровня."""
    previous_path = sys.path.copy()
    try:
        sys.path.insert(0, str(EXPERIMENT_CODE))
        return importlib.import_module("analyze"), importlib.import_module("measure_compactness")
    finally:
        sys.path[:] = previous_path


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _summarize_series(directory, config, summarize):
    rows = [json.loads(line) for line in (directory / "results" / config["file"])
            .read_text(encoding="utf-8").splitlines() if line.strip()]
    return summarize(rows, config["conditions"], config["pairs"])


def load_metrics(root: Path) -> dict:
    """Пересчитать исторические журналы и перекодировать сохранённые AST в памяти."""
    root = Path(root)
    analyze, compactness = _analysis_modules()
    experiment = root / "experiment"
    first = _summarize_series(experiment, analyze.SERIES[1], analyze.summarize)
    second = _summarize_series(experiment, analyze.SERIES[2], analyze.summarize)
    return {
        "confidence_pct": CONFIDENCE_PERCENT,
        "total_runs": first["n_runs"] + second["n_runs"],
        "series1": first,
        "series2": second,
        "compactness": compactness.build_report(experiment),
        "sensitivity": _read_json(experiment / "results" / "sensitivity_k.json"),
        "stats": _read_json(root / "typst" / "stats.json"),
    }
