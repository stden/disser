#!/usr/bin/env python3
"""ADSL-K — ADSL с формализованным предметным знанием (вторая серия эксперимента).

Предметное знание эксперта — определения показателей, периодов и порогов — задано
один раз в реестре ``KNOWLEDGE``. Из него же порождается текстовый глоссарий
(``glossary_markdown``), который получают агенты условия «знание в тексте»;
тем самым содержание знания в условиях совпадает, различается лишь форма —
текст против исполнимых конструкций языка.

ADSL-K сводится к базовому ADSL (``adsl.py``) переписыванием программы:
- шаг ``metric`` — вычисление именованного показателя с правилами реестра
  (обязательные столбцы, исключение строк без населения, правило нуля);
- условие фильтра ``{"col", "op": "in_set", "value": имя_множества}``;
- выражения ``change_pct`` и ``share_pct`` с округлением по правилу реестра;
- столбцы показателей в результате округляются по реестру автоматически.

    python3 adsl_k.py check program.json
    python3 adsl_k.py run program.json [каталог_данных]
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pandas as pd

import adsl

FATAL = "со смертельным исходом"

KNOWLEDGE = {
    "metrics": {
        "social_risk": {"title": "Социальный риск", "meaning": "число погибших на 100 тыс. населения",
                        "num": "dead", "den": "population", "scale": 100_000, "decimals": 2, "per_population": True},
        "accident_rate": {"title": "Аварийность", "meaning": "число ДТП на 100 тыс. населения",
                          "num": "accidents", "den": "population", "scale": 100_000, "decimals": 2, "per_population": True},
        "severity": {"title": "Тяжесть последствий", "meaning": "число погибших на 100 пострадавших: "
                     "погибшие / (погибшие + раненые) × 100; если пострадавших нет, показатель равен 0",
                     "num": "dead", "den": ["dead", "injured"], "scale": 100, "decimals": 1, "zero_if_empty": True},
    },
    "sets": {
        "summer": {"col": "month", "values": [6, 7, 8], "meaning": "летний период — июнь, июль, август"},
        "winter": {"col": "month", "values": [1, 2, 12], "meaning": "зимний период года — январь, февраль и декабрь того же календарного года"},
        "fatal": {"col": "severity", "values": [FATAL], "meaning": "смертельные ДТП — записи со степенью тяжести «со смертельным исходом»"},
    },
    "thresholds": {
        "large_region": {"col": "population", "op": ">=", "value": 1_000_000,
                         "meaning": "крупный регион — регион с населением не менее 1 млн человек в соответствующем году"},
    },
    "rules": [
        "Показатели на 100 тыс. населения рассчитываются только для регионов, по которым есть данные о населении "
        "за соответствующий год; регионы без таких данных исключаются (а не получают ноль).",
        "Показатель «по стране» рассчитывается по суммарным величинам: например, социальный риск по стране — "
        "сумма погибших по всем регионам с данными о населении, делённая на сумму их населения, × 100 000 "
        "(а не среднее значений регионов).",
        "Изменения показателей и доли выражаются в процентах и округляются до одного знака; сравнение "
        "и вычисление изменений ведётся по неокруглённым значениям, округляется только итог.",
        "Сопоставление двух периодов или лет ведётся по регионам, для которых показатель определён в обоих.",
        "Ранжирование регионов — по убыванию показателя, при равенстве — по алфавиту.",
    ],
}
PCT_DECIMALS = 1


def _digits(n: int) -> str:
    return {0: "целого", 1: "одного знака", 2: "двух знаков", 3: "трёх знаков"}.get(n, f"{n} знаков")


def glossary_markdown() -> str:
    """Текстовая форма того же знания — для условия «глоссарий»."""
    k = KNOWLEDGE
    lines = ["# Глоссарий предметной области (определения эксперта)", "", "## Показатели", ""]
    for mid, m in k["metrics"].items():
        lines.append(f"- **{m['title']}** (`{mid}`) — {m['meaning']}; округление до {_digits(m['decimals'])}.")
    lines += ["", "## Периоды, множества и пороги", ""]
    for s in k["sets"].values():
        lines.append(f"- {s['meaning'][0].upper() + s['meaning'][1:]}.")
    for t in k["thresholds"].values():
        lines.append(f"- {t['meaning'][0].upper() + t['meaning'][1:]}.")
    lines += ["", "## Правила расчёта", ""] + [f"- {r}" for r in k["rules"]]
    return "\n".join(lines) + "\n"


def _rewrite_expr(e, errors, where):
    if not isinstance(e, dict) or "col" in e:
        return e
    op, args = e.get("op"), [_rewrite_expr(a, errors, where) for a in e.get("args", [])]
    if op in {"change_pct", "share_pct"}:
        if len(args) != 2:
            errors.append(f"{where}: {op} ожидает два аргумента")
            return {"op": "+", "args": [0, 0]}
        x, y = args
        num = {"op": "-", "args": [x, y]} if op == "change_pct" else x
        return {"op": "round", "args": [{"op": "*", "args": [{"op": "/", "args": [num, y]}, 100]}, PCT_DECIMALS]}
    return {**e, "args": args}


def _rewrite_cond(c, errors, where):
    if isinstance(c, dict) and c.get("op") == "in_set":
        s = KNOWLEDGE["sets"].get(c.get("value"))
        if s is None:
            errors.append(f"{where}: неизвестное множество {c.get('value')!r}; доступны {sorted(KNOWLEDGE['sets'])}")
            return {"col": c.get("col"), "op": "in", "value": []}
        if c.get("col") != s["col"]:
            errors.append(f"{where}: множество '{c['value']}' применимо к столбцу '{s['col']}', а не к '{c.get('col')}'")
        return {"col": s["col"], "op": "in", "value": s["values"]}
    if isinstance(c, dict) and c.get("op") == "above_threshold":
        t = KNOWLEDGE["thresholds"].get(c.get("value"))
        if t is None:
            errors.append(f"{where}: неизвестный порог {c.get('value')!r}; доступны {sorted(KNOWLEDGE['thresholds'])}")
            return {"col": c.get("col"), "op": ">=", "value": 0}
        if c.get("col") != t["col"]:
            errors.append(f"{where}: порог '{c['value']}' применим к столбцу '{t['col']}'")
        return {"col": t["col"], "op": t["op"], "value": t["value"]}
    return c


def desugar(program: dict) -> tuple[dict, list[str]]:
    """Свести ADSL-K к базовому ADSL; вернуть программу и ошибки уровня знаний."""
    errors: list[str] = []
    out = copy.deepcopy(program)
    steps, metric_cols = [], {}
    for i, step in enumerate(out.get("steps", []), 1):
        if not isinstance(step, dict) or len(step) != 1:
            steps.append(step)
            continue
        (kind, a), = step.items()
        where = f"шаг {i} ({kind})"
        if kind == "metric":
            m = KNOWLEDGE["metrics"].get(a.get("name"))
            if m is None:
                errors.append(f"{where}: неизвестный показатель {a.get('name')!r}; доступны {sorted(KNOWLEDGE['metrics'])}")
                continue
            col, src, tgt = a.get("col", a["name"]), a.get("table"), a.get("as")
            tmp = f"__{tgt}_src"
            if m.get("per_population"):
                steps.append({"filter": {"table": src, "where": [{"col": "population", "op": ">", "value": 0}], "as": tmp}})
                src = tmp
            num = {"col": m["num"]}
            den = {"col": m["den"]} if isinstance(m["den"], str) else {"op": "+", "args": [{"col": c} for c in m["den"]]}
            val = {"op": "*", "args": [{"op": "/", "args": [num, den]}, m["scale"]]}
            if m.get("zero_if_empty"):
                val = {"op": "if", "args": [{"op": ">", "args": [den, 0]}, val, 0]}
            steps.append({"derive": {"table": src, "cols": {col: val}, "as": tgt}})
            metric_cols[col] = m["decimals"]
            continue
        if kind == "filter" and isinstance(a, dict):
            a["where"] = [_rewrite_cond(c, errors, where) for c in a.get("where", [])]
        if kind == "derive" and isinstance(a, dict):
            a["cols"] = {k: _rewrite_expr(v, errors, f"{where} '{k}'") for k, v in (a.get("cols") or {}).items()}
        steps.append(step)
    res = out.get("output", {})
    rounding = {c: d for c, d in metric_cols.items() if c in res.get("columns", [])}
    if rounding and isinstance(res, dict) and res.get("table"):
        steps.append({"derive": {"table": res["table"], "cols": {c: {"op": "round", "args": [{"col": c}, d]} for c, d in rounding.items()},
                                 "as": "__rounded"}})
        res["table"] = "__rounded"
    out["steps"] = steps
    return out, errors


def check(program: dict) -> list[str]:
    base, errors = desugar(program)
    return errors + adsl.check(base)


def run(program: dict, accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    base, errors = desugar(program)
    if errors:
        raise adsl.ADSLError(errors)
    return adsl.run(base, accidents, population)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in {"check", "run"}:
        print(__doc__)
        return 2
    program = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    errors = check(program)
    if errors:
        print("ОШИБКИ:\n" + "\n".join(f"- {e}" for e in errors))
        return 1
    if argv[0] == "check":
        print("OK: программа корректна")
        return 0
    data = Path(argv[2]) if len(argv) > 2 else Path(".")
    df = run(program, pd.read_csv(data / "accidents.csv"), pd.read_csv(data / "population.csv"))
    print(df.to_csv(index=False), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


EXTENSION_DOC = """
## Расширение ADSL-K: предметное знание как конструкции языка

Определения эксперта (показатели, периоды, пороги) встроены в язык; при проверке и исполнении
они применяются автоматически.

- Шаг `metric`: `{"metric": {"table": t, "name": показатель, "col": имя_столбца, "as": результат}}` —
  добавляет столбец показателя (`col` по умолчанию совпадает с `name`). Требует в таблице столбцов,
  из которых показатель вычисляется; для показателей на население строки без данных о населении
  исключаются автоматически. В результате (`output`) столбцы показателей округляются по правилу реестра.
- Условие фильтра `{"col": c, "op": "in_set", "value": множество}` — принадлежность предметному множеству.
- Условие фильтра `{"col": c, "op": "above_threshold", "value": порог}` — превышение предметного порога.
- Выражения `{"op": "change_pct", "args": [новое, старое]}` и `{"op": "share_pct", "args": [часть, целое]}` —
  изменение и доля в процентах с округлением по правилу реестра.
"""


def dsl_docs(base_doc: str) -> str:
    """Описание ADSL-K для агента: базовый язык + расширение + реестр знания в терминах языка."""
    k = KNOWLEDGE
    lines = [base_doc.replace("adsl.py", "adsl_k.py"), EXTENSION_DOC, "### Реестр знания", "", "Показатели (`metric`):", ""]
    for mid, m in k["metrics"].items():
        need = [m["num"]] + ([m["den"]] if isinstance(m["den"], str) else [c for c in m["den"] if c != m["num"]])
        lines.append(f"- `{mid}` — {m['title'].lower()}: {m['meaning']} (требует столбцов: {', '.join(need)}); округление до {_digits(m['decimals'])}.")
    lines += ["", "Множества (`in_set`):", ""] + [f"- `{sid}` (столбец `{s['col']}`) — {s['meaning']}." for sid, s in k["sets"].items()]
    lines += ["", "Пороги (`above_threshold`):", ""] + [f"- `{tid}` (столбец `{t['col']}`) — {t['meaning']}." for tid, t in k["thresholds"].items()]
    lines += ["", "Правила расчёта:", ""] + [f"- {r}" for r in k["rules"]]
    return "\n".join(lines) + "\n"
