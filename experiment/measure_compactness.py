#!/usr/bin/env python3
"""Последующее перекодирование сохранённых программ; новые прогоны ИИ не выполняются."""

from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
from statistics import median

import adsl_k
from adsl_k_text import format_program
from harness import lexical_tokens
from tasks_k import TASKS_K

HERE = Path(__file__).parent
CONDITIONS = ("K_A_none", "K_B_glossary", "K_C_dsl")
METHOD = (
    "post-hoc re-encoding: детерминированная перезапись сохранённых JSON AST в текстовый ADSL-K; "
    "не новые прогоны ИИ и не новая оценка корректности генерации. "
    "Все записи runs_k.jsonl учитываются независимо от исторического исхода. "
    "Лексемы подсчитываются прежней функцией harness.lexical_tokens; это не токены модели. "
    "Медианы исходников включают все читаемые артефакты, даже невалидные; "
    "медиана текста включает все представимые AST, даже с семантическими ошибками. "
    "Снижение для DSL рассчитывается по медианам одной и той же пары доступных представлений."
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _encode(record: dict, source: str):
    try:
        program = json.loads(source)
    except ValueError as error:
        record.update(status="invalid_json", error=str(error))
        return
    try:
        compact = format_program(program)
    except (ValueError, RecursionError) as error:
        record.update(status="unrepresentable_ast", error=str(error))
        return
    record.update(status="encoded", compact_tokens=lexical_tokens(compact), compact_text=compact)
    try:
        record["validation_errors"] = adsl_k.check(program)
    except (TypeError, ValueError, KeyError, AttributeError, RecursionError) as error:
        record["validation_errors"] = [f"Прежний валидатор не обработал AST: {error}"]


def _artifact(path: Path, relative: str, language: str) -> dict:
    record = {"source": relative, "status": "missing"}
    if not path.is_file():
        return record
    try:
        source = path.read_text(encoding="utf-8")
        record.update(sha256=_sha256(path), original_tokens=lexical_tokens(source))
    except (OSError, UnicodeError) as error:
        record.update(status="read_error", error=str(error))
        return record
    if language == "dsl":
        _encode(record, source)
        return record
    try:
        ast.parse(source)
        record["status"] = "measured"
    except (SyntaxError, ValueError) as error:
        record.update(status="invalid_python", error=str(error))
    return record


def _median(values: list):
    return median(values) if values else None


def _summary(records: list[dict]) -> dict:
    originals = [row["original_tokens"] for row in records if "original_tokens" in row]
    encoded = [row for row in records if "compact_tokens" in row]
    paired_original = _median([row["original_tokens"] for row in encoded])
    compact = _median([row["compact_tokens"] for row in encoded])
    reduction = 100 * (1 - compact / paired_original) if paired_original else None
    return {
        "records": len(records), "measured_originals": len(originals), "encoded": len(encoded),
        "statuses": dict(sorted(Counter(row["status"] for row in records).items())),
        "original_median": _median(originals), "paired_original_median": paired_original,
        "compact_median": compact, "median_reduction_pct": reduction,
        "semantic_error_artifacts": sum(bool(row.get("validation_errors")) for row in records),
    }


def build_report(root: Path = HERE) -> dict:
    """Учесть журнал целиком и измерить доступные исходники без изменения результатов."""
    log = root / "results" / "runs_k.jsonl"
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    identifiers = [row["run_id"] for row in rows]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("повторный run_id в журнале; единица наблюдения неоднозначна")
    artifacts = []
    for row in sorted(rows, key=lambda row: row["run_id"]):
        condition = row["condition"]
        if condition not in CONDITIONS:
            raise ValueError(f"неизвестное условие {condition!r}")
        language = "dsl" if condition == "K_C_dsl" else "python"
        filename = "program.json" if language == "dsl" else "solution.py"
        relative = Path("results/artifacts_k") / row["run_id"] / filename
        record = _artifact(root / relative, relative.as_posix(), language)
        record.update(run_id=row["run_id"], condition=condition, historical_outcome=row.get("outcome"),
                      recorded_review_tokens=row.get("review_tokens"))
        artifacts.append(record)
    references = []
    for task in sorted(TASKS_K, key=lambda task: task.id):
        path = root / "reference_programs_k" / (task.id + ".json")
        record = _artifact(path, path.relative_to(root).as_posix(), "dsl")
        record["id"] = task.id
        references.append(record)
    sources = ("adsl_k_text.py", "measure_compactness.py", "harness.py", "adsl_k.py", "adsl_check.py", "adsl_run.py", "tasks_k.py")
    return {
        "method": METHOD,
        "reproduce": "python3 experiment/measure_compactness.py",
        "environment": {"python": platform.python_version(), "pandas": importlib.metadata.version("pandas"), "numpy": importlib.metadata.version("numpy")},
        "provenance": {"runs_k_sha256": _sha256(log), "code_sha256": {name: _sha256(HERE / name) for name in sources}},
        "conditions": {condition: _summary([row for row in artifacts if row["condition"] == condition]) for condition in CONDITIONS},
        "reference_summary": _summary(references), "artifacts": artifacts, "references": references,
    }


def render_markdown(report: dict) -> str:
    lines = ["# Компактность текстового ADSL-K", "", report["method"], "",
             "Сохранённые Python-исходники сравниваются в исходной форме; глоссарий и спецификация в их объём не включены.", "",
             "| Условие | Записи | Прочитано | Перекодировано | Медиана исходника | Медиана текста |",
             "|---|---:|---:|---:|---:|---:|"]
    for condition, stats in report["conditions"].items():
        compact = stats["compact_median"] if stats["compact_median"] is not None else "—"
        lines.append(f"| {condition} | {stats['records']} | {stats['measured_originals']} | {stats['encoded']} | {stats['original_median']} | {compact} |")
    stats = report["conditions"]["K_C_dsl"]
    if stats["median_reduction_pct"] is not None:
        lines += ["", f"Для доступных пар DSL медиана меняется с {stats['paired_original_median']} до {stats['compact_median']} лексем; снижение отношения медиан — {stats['median_reduction_pct']:.2f}%. Это не медиана индивидуальных процентов."]
    lines += ["", "Учёт артефактов:", ""]
    for condition, stats in report["conditions"].items():
        lines.append(f"- {condition}: {json.dumps(stats['statuses'], ensure_ascii=False)}; с ошибками прежнего валидатора: {stats['semantic_error_artifacts']}.")
    lines += ["", "Исторические исходы (включены все):", ""]
    for condition in CONDITIONS:
        outcomes = Counter(str(row["historical_outcome"]) for row in report["artifacts"] if row["condition"] == condition)
        lines.append(f"- {condition}: {json.dumps(dict(sorted(outcomes.items())), ensure_ascii=False)}.")
    lines += ["", "Десять эталонных программ рассматриваются отдельно от решений агента:", "",
              "| Эталон | Статус | JSON, лексем | Текст, лексем |", "|---|---|---:|---:|"]
    for row in report["references"]:
        lines.append(f"| {row['id']} | {row['status']} | {row.get('original_tokens', '—')} | {row.get('compact_tokens', '—')} |")
    stats = report["reference_summary"]
    lines += ["", f"Медианы эталонов: JSON {stats['original_median']}, текст {stats['compact_median']}; учтено {stats['records']} программ.", "",
              "JSON-отчёт содержит каждую запись, статусы отсутствующих и невалидных файлов, SHA-256 исходников, исторический исход и полные полученные тексты. Ошибочные решения не исключались.", "",
              "Воспроизведение из корня репозитория:", "", "```bash", report["reproduce"], "```", "",
              "Окружение: " + ", ".join(f"{name} {version}" for name, version in report["environment"].items()) + ".", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--output", type=Path, help="база имён нового JSON/Markdown-отчёта")
    args = parser.parse_args(argv)
    report = build_report(args.root)
    output = args.output or args.root / "derived" / "compactness"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output.with_suffix(".md").write_text(render_markdown(report), encoding="utf-8")
    print(f"Созданы {output.with_suffix('.json')} и {output.with_suffix('.md')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
