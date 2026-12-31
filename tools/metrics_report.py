#!/usr/bin/env python3
"""Автоматический подсчёт и сводный отчёт по измеряемым метрикам репозитория."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.thesis_dsl.metrics import load_metrics  # noqa: E402


def build_metrics_report(root: Path = ROOT) -> dict:
    """Собрать полный набор пересчитанных метрик из исходных журналов и артефактов."""
    return load_metrics(Path(root))


def _fmt_outcomes(counts: dict[str, int]) -> str:
    return ", ".join(f"`{name}`: {value}" for name, value in sorted(counts.items()))


def render_markdown(metrics: dict) -> str:
    """Сформировать сводку всех расчётных метрик в формате Markdown."""
    s1 = metrics["series1"]["by_condition"]
    s2 = metrics["series2"]["by_condition"]
    op1 = metrics["operational"]["series1"]
    op2 = metrics["operational"]["series2"]
    eff = metrics["effect_sizes"]
    lex = metrics["lexical_efficiency"]
    ver = metrics["verification"]
    qual = metrics["quality"]
    pilot = metrics["pilot"]
    stats = metrics["stats"]

    lines = [
        "# Сводка автоматически рассчитываемых метрик диссертации",
        "",
        "Отчёт формируется детерминированно командой `python3 tools/metrics_report.py` "
        "из защищённых журналов эксперимента (`runs.jsonl`, `runs_k.jsonl`), перекодирования AST, "
        "формализации Lean 4, карты BDD-покрытия и декларативной модели диссертации.",
        "",
        f"- Всего прогонов вычислительного эксперимента: **{metrics['total_runs']}** "
        f"(серия 1: {metrics['series1']['n_runs']}, серия 2: {metrics['series2']['n_runs']}).",
        f"- Объём рукописи (`typst/stats.json`): **{stats['pages']}** стр., **{stats['figures']}** рис., "
        f"**{stats['tables']}** табл., **{stats['sources']}** источников.",
        "",
        "## 1. Точность, воспроизводимость повторов и стоимость по условиям",
        "",
        "| Серия / условие | `pass` / `n` | Доля, % | `pass@2`, % | `pass^2`, % | Разрыв, п.п. | Медиана `wall_s` | Медиана `turns` | Стоимость `pass`, \\$ | Таксономия исходов |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    rows_meta = [
        ("Серия 1: Python (`A_python`)", s1["A_python"], op1["A_python"]),
        ("Серия 1: EARS+Python (`B_spec`)", s1["B_spec"], op1["B_spec"]),
        ("Серия 1: ADSL (`C_dsl`)", s1["C_dsl"], op1["C_dsl"]),
        ("Серия 2: без знания (`K_A_none`)", s2["K_A_none"], op2["K_A_none"]),
        ("Серия 2: глоссарий (`K_B_glossary`)", s2["K_B_glossary"], op2["K_B_glossary"]),
        ("Серия 2: ADSL-K (`K_C_dsl`)", s2["K_C_dsl"], op2["K_C_dsl"]),
    ]
    for label, acc, op in rows_meta:
        lines.append(
            f"| {label} | {acc['pass']}/{acc['n']} | {acc['rate'] * 100:.1f} | "
            f"{op['pass_at_2_pct']:.1f} | {op['pass_both_pct']:.1f} | {op['consistency_gap_pp']:.1f} | "
            f"{op['median_wall_s']:.1f} | {op['median_turns']:.1f} | {op['cost_per_pass_usd']:.3f} | "
            f"{_fmt_outcomes(op['outcome_counts'])} |"
        )

    lines.extend([
        "",
        "## 2. Величины эффекта для ключевых парных сравнений",
        "",
        "| Сравнение | Разность долей (RD), п.п. | Относительный риск (RR) | Коэн $h$ |",
        "|---|---:|---:|---:|",
    ])
    effect_labels = [
        ("Серия 2: `K_C_dsl` vs `K_A_none`", "s2_dsl_vs_none"),
        ("Серия 2: `K_B_glossary` vs `K_A_none`", "s2_glossary_vs_none"),
        ("Серия 2: `K_C_dsl` vs `K_B_glossary` (строгая)", "s2_dsl_vs_glossary"),
        ("Серия 1: `C_dsl` vs `A_python`", "s1_dsl_vs_python"),
        ("Серия 1: `B_spec` vs `A_python`", "s1_spec_vs_python"),
    ]
    for label, key in effect_labels:
        item = eff[key]
        rr_text = f"{item['relative_risk']:.2f}×" if item["relative_risk"] is not None else "—"
        lines.append(
            f"| {label} | {item['risk_diff_pp']:+.1f} | {rr_text} | {item['cohens_h']:+.2f} |"
        )

    lines.extend([
        "",
        "## 3. Разбивка по моделям (`haiku` vs `sonnet`)",
        "",
        "| Условие | Модель | `pass` / `n` | Доля, % | Медиана `wall_s` | Стоимость `pass`, \\$ |",
        "|---|---|---:|---:|---:|---:|",
    ])
    for cond_name, op in [
        ("A_python", op1["A_python"]),
        ("B_spec", op1["B_spec"]),
        ("C_dsl", op1["C_dsl"]),
        ("K_A_none", op2["K_A_none"]),
        ("K_B_glossary", op2["K_B_glossary"]),
        ("K_C_dsl", op2["K_C_dsl"]),
    ]:
        for model_name, model_stats in sorted(op["by_model"].items()):
            lines.append(
                f"| `{cond_name}` | `{model_name}` | {model_stats['pass']}/{model_stats['n']} | "
                f"{model_stats['rate_pct']:.1f} | {model_stats['median_wall_s']:.1f} | "
                f"{model_stats['cost_per_pass_usd']:.3f} |"
            )

    lines.extend([
        "",
        "## 4. Лексическая компактность, пилот и инженерная верификация",
        "",
        "| Метрика | Значение | Источник подсчёта |",
        "|---|---:|---|",
        f"| Коэффициент сжатия AST агента (JSON → текст ADSL-K) | {lex['json_to_text_ratio']:.2f}× | `measure_compactness.py` |",
        f"| Коэффициент сжатия эталонов (JSON → текст ADSL-K) | {lex['ref_json_to_text_ratio']:.2f}× | `measure_compactness.py` |",
        f"| Компактность текста ADSL-K против Python (`K_A_none`) | {lex['python_to_text_ratio']:.2f}× | `measure_compactness.py` |",
        f"| Компактность текста ADSL-K против Python (`K_B_glossary`) | {lex['glossary_python_to_text_ratio']:.2f}× | `measure_compactness.py` |",
        f"| Пилотный проект: спецификации / навыки / MCP / сценарии | {pilot['specifications']} / {pilot['skills']} / {pilot['mcp_tools']} / {pilot['scenario_definitions']} | `tools/thesis_dsl/pilot.py` |",
        f"| Lean 4: модули / строки / теоремы / `#guard` / аудит аксиом | {ver['lean_modules']} / {ver['lean_lines']} / {ver['lean_theorems']} / {ver['lean_guards']} / {ver['lean_audited']} | `lean/Disser/**/*.lean` |",
        f"| BDD: файлов / сценариев / элементов карты покрытия | {qual['bdd_features']} / {qual['bdd_scenarios']} / {ver['bdd_items']} | `features/*.feature`, `bdd/coverage.json` |",
        f"| Мутационная проверка BDD: обнаружено / всего | {ver['mutations_detected']} / {ver['mutations_total']} | `bdd/mutation-report.json` |",
        f"| Автотесты `pytest`: файлов / тестовых функций | {qual['pytest_files']} / {qual['pytest_functions']} | `tests/test_*.py` |",
        f"| Защищённые SHA-256 артефакты эксперимента | {qual['protected_artifacts']} | `docs/progress/defense-protected-2026-11-14.sha256` |",
        f"| Реестр гипотез (`H1`–`H12`): проверено / план / всего | {qual['hypotheses_tested']} / {qual['hypotheses_planned']} / {qual['hypotheses_total']} | `experiment/README.md` |",
        f"| Узлы модели диссертации (`model.json`) | {ver['model_nodes']} ({', '.join(f'{k}: {v}' for k, v in qual['model_nodes_by_status'].items())}) | `specs/dissertation/model.json` |",
    ])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Корень репозитория")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Формат вывода")
    parser.add_argument("--output", type=Path, default=None, help="Путь сохранения отчёта")
    args = parser.parse_args(argv)

    data = build_metrics_report(args.root)
    rendered = (
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if args.format == "json"
        else render_markdown(data)
    )
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
