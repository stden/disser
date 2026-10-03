#!/usr/bin/env python3
"""ADSL — экспериментальный декларативный язык аналитики ДТП (по мотивам data_dsl пилота).

Программа — JSON-объект:
    {"steps": [ {<операция>: {...}}, ... ],
     "output": {"table": ..., "columns": [...], "sort": [[col, "asc"|"desc"], ...], "limit": N}}

Исходные таблицы: ``accidents`` и ``population`` (схема — ``SCHEMA``).
Модуль даёт валидатор (статическая проверка имён таблиц, столбцов и типов на каждом
шаге — до исполнения) и интерпретатор на pandas.

    python3 adsl.py check program.json                  # только проверка
    python3 adsl.py run program.json [каталог_данных]   # проверка + исполнение, вывод CSV
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NUM, STR = "num", "str"
SCHEMA = {
    "accidents": {"region": STR, "year": NUM, "month": NUM, "category": STR, "severity": STR,
                  "accidents": NUM, "dead": NUM, "injured": NUM},
    "population": {"region": STR, "year": NUM, "population": NUM},
}
AGG_FUNCS = {"sum", "mean", "count", "min", "max", "nunique"}
CMP_OPS = {"==", "!=", ">", ">=", "<", "<="}
ARITH_OPS = {"+", "-", "*", "/"}
EXPR_OPS = ARITH_OPS | CMP_OPS | {"round", "abs", "if"}
WINDOW_FUNCS = {"sum", "mean", "rank", "cumsum", "lag"}
JOIN_HOW = {"inner", "left", "cross"}


class ADSLError(Exception):
    """Ошибка программы ADSL; ``errors`` — список сообщений валидатора."""

    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


# --------------------------------------------------------------------------- валидатор

def _need_cols(errors, where, schema, cols, numeric=False):
    for c in cols:
        if c not in schema:
            errors.append(f"{where}: столбец '{c}' не существует; доступны: {sorted(schema)}")
        elif numeric and schema[c] != NUM:
            errors.append(f"{where}: столбец '{c}' не числовой")


def _expr_type(errors, where, schema, e):
    """Тип выражения derive/filter: число, строка; столбец задаётся {"col": имя}."""
    if isinstance(e, bool) or e is None:
        errors.append(f"{where}: недопустимое значение {e!r}")
        return NUM
    if isinstance(e, (int, float)):
        return NUM
    if isinstance(e, str):
        return STR
    if not isinstance(e, dict):
        errors.append(f"{where}: выражение должно быть числом, строкой или объектом, получено {e!r}")
        return NUM
    if "col" in e:
        _need_cols(errors, where, schema, [e["col"]])
        return schema.get(e["col"], NUM)
    op = e.get("op")
    args = e.get("args", [])
    if op not in EXPR_OPS:
        errors.append(f"{where}: неизвестная операция выражения {op!r}; допустимы {sorted(EXPR_OPS)}")
        return NUM
    if op == "round":
        if len(args) != 2 or not isinstance(args[1], int):
            errors.append(f"{where}: round ожидает [выражение, число_знаков]")
        elif _expr_type(errors, where, schema, args[0]) != NUM:
            errors.append(f"{where}: round применим только к числу")
        return NUM
    if op == "abs":
        if len(args) != 1 or _expr_type(errors, where, schema, args[0]) != NUM:
            errors.append(f"{where}: abs ожидает одно числовое выражение")
        return NUM
    if op == "if":
        if len(args) != 3:
            errors.append(f"{where}: if ожидает [условие, значение_да, значение_нет]")
            return NUM
        for a in args:
            _expr_type(errors, where, schema, a)
        return NUM
    if len(args) != 2:
        errors.append(f"{where}: операция '{op}' ожидает два аргумента")
        return NUM
    types = [_expr_type(errors, where, schema, a) for a in args]
    if op in ARITH_OPS and STR in types:
        errors.append(f"{where}: арифметика '{op}' над строкой")
    if op in CMP_OPS - {"==", "!="} and types[0] != types[1]:
        errors.append(f"{where}: сравнение '{op}' разнотипных значений")
    return NUM


def _check_filter(errors, where, schema, conds):
    if not isinstance(conds, list) or not conds:
        errors.append(f"{where}: 'where' — непустой список условий")
        return
    for c in conds:
        if not isinstance(c, dict) or "col" not in c or "op" not in c:
            errors.append(f"{where}: условие должно иметь вид {{'col','op','value'}}: {c!r}")
            continue
        _need_cols(errors, where, schema, [c["col"]])
        if c["op"] == "in":
            if not isinstance(c.get("value"), list):
                errors.append(f"{where}: для 'in' значение — список")
        elif c["op"] not in CMP_OPS:
            errors.append(f"{where}: неизвестная операция сравнения {c['op']!r}")


def check(program: dict) -> list[str]:
    """Статически проверить программу; вернуть список ошибок (пустой — корректна)."""
    errors: list[str] = []
    tables = {name: dict(cols) for name, cols in SCHEMA.items()}
    steps = program.get("steps")
    if not isinstance(steps, list):
        return ["программа должна содержать список 'steps'"]
    for i, step in enumerate(steps, 1):
        if not isinstance(step, dict) or len(step) != 1:
            errors.append(f"шаг {i}: должен быть объектом с одной операцией")
            continue
        (kind, a), = step.items()
        where = f"шаг {i} ({kind})"
        if not isinstance(a, dict):
            errors.append(f"{where}: параметры должны быть объектом")
            continue
        target = a.get("as")
        if not isinstance(target, str) or not target:
            errors.append(f"{where}: не задано имя результата 'as'")
            continue
        if target in SCHEMA:
            errors.append(f"{where}: нельзя переопределять исходную таблицу '{target}'")
        src = a.get("table", a.get("left"))
        if src not in tables:
            errors.append(f"{where}: таблица '{src}' не определена; доступны: {sorted(tables)}")
            tables[target] = {}
            continue
        schema = tables[src]
        if kind == "filter":
            _check_filter(errors, where, schema, a.get("where"))
            tables[target] = dict(schema)
        elif kind == "group":
            by = a.get("by", [])
            _need_cols(errors, where, schema, by)
            out = {c: schema.get(c, STR) for c in by}
            for name, spec in (a.get("agg") or {}).items():
                if not (isinstance(spec, list) and len(spec) == 2):
                    errors.append(f"{where}: агрегат '{name}' задаётся как [функция, столбец]")
                    continue
                fn, col = spec
                if fn not in AGG_FUNCS:
                    errors.append(f"{where}: неизвестная функция агрегации {fn!r}")
                _need_cols(errors, where, schema, [col], numeric=fn in {"sum", "mean"})
                out[name] = NUM
            if not a.get("agg"):
                errors.append(f"{where}: не задан ни один агрегат 'agg'")
            tables[target] = out
        elif kind == "join":
            right = a.get("right")
            how = a.get("how", "inner")
            if right not in tables:
                errors.append(f"{where}: таблица '{right}' не определена")
                tables[target] = dict(schema)
                continue
            if how not in JOIN_HOW:
                errors.append(f"{where}: неизвестный тип соединения {how!r}")
            on = a.get("on", [])
            if how != "cross":
                if not on:
                    errors.append(f"{where}: не заданы ключи соединения 'on'")
                _need_cols(errors, where + " слева", schema, on)
                _need_cols(errors, where + " справа", tables[right], on)
            out = dict(schema)
            for c, t in tables[right].items():
                if c in out and c not in on:
                    errors.append(f"{where}: столбец '{c}' есть в обеих таблицах — переименуйте (select) до соединения")
                out[c] = t
            tables[target] = out
        elif kind == "derive":
            out = dict(schema)
            for name, expr in (a.get("cols") or {}).items():
                out[name] = _expr_type(errors, f"{where} '{name}'", out, expr)
            if not a.get("cols"):
                errors.append(f"{where}: не задан ни один столбец 'cols'")
            tables[target] = out
        elif kind == "window":
            out = dict(schema)
            for name, w in (a.get("cols") or {}).items():
                fn = w.get("fn")
                if fn not in WINDOW_FUNCS:
                    errors.append(f"{where} '{name}': неизвестная оконная функция {fn!r}")
                _need_cols(errors, f"{where} '{name}'", out, w.get("partition", []))
                for col, _dir in w.get("order", []):
                    _need_cols(errors, f"{where} '{name}'", out, [col])
                if fn != "rank":
                    _need_cols(errors, f"{where} '{name}'", out, [w.get("col")], numeric=True)
                if fn in {"rank", "cumsum", "lag"} and not w.get("order"):
                    errors.append(f"{where} '{name}': для '{fn}' нужен порядок 'order'")
                out[name] = NUM
            tables[target] = out
        elif kind == "select":
            out = {}
            for item in a.get("columns", []):
                col, alias = (item, item) if isinstance(item, str) else (item.get("col"), item.get("as", item.get("col")))
                _need_cols(errors, where, schema, [col])
                out[alias] = schema.get(col, STR)
            tables[target] = out
        else:
            errors.append(f"{where}: неизвестная операция '{kind}'; допустимы filter, group, join, derive, window, select")
            tables[target] = dict(schema)
    out = program.get("output")
    if not isinstance(out, dict) or out.get("table") not in tables:
        errors.append(f"output: не задана или не определена таблица результата; доступны: {sorted(tables)}")
        return errors
    schema = tables[out["table"]]
    _need_cols(errors, "output", schema, out.get("columns", []))
    for item in out.get("sort", []):
        if not (isinstance(item, list) and len(item) == 2 and item[1] in {"asc", "desc"}):
            errors.append(f"output: элемент сортировки задаётся как [столбец, 'asc'|'desc']: {item!r}")
            continue
        _need_cols(errors, "output.sort", schema, [item[0]])
    return errors


# --------------------------------------------------------------------------- интерпретатор

def _eval(df: pd.DataFrame, e):
    if isinstance(e, (int, float, str)):
        return e
    if "col" in e:
        return df[e["col"]]
    op, args = e["op"], e.get("args", [])
    if op == "round":
        return pd.Series(_eval(df, args[0]), index=df.index).astype(float).round(args[1])
    if op == "abs":
        return pd.Series(_eval(df, args[0]), index=df.index).abs()
    if op == "if":
        cond = pd.Series(_eval(df, args[0]), index=df.index).astype(bool)
        return pd.Series(np.where(cond, _eval(df, args[1]), _eval(df, args[2])), index=df.index)
    x, y = (_eval(df, a) for a in args)
    if op == "+":
        return x + y
    if op == "-":
        return x - y
    if op == "*":
        return x * y
    if op == "/":
        y = pd.Series(y, index=df.index).astype(float).replace(0, np.nan)
        return x / y  # деление на ноль даёт пропуск, а не бесконечность
    cmp = {"==": np.equal, "!=": np.not_equal, ">": np.greater, ">=": np.greater_equal,
           "<": np.less, "<=": np.less_equal}[op]
    return pd.Series(cmp(x, y), index=df.index).astype(float)


def _filter(df, conds):
    mask = pd.Series(True, index=df.index)
    for c in conds:
        s, v = df[c["col"]], c.get("value")
        if c["op"] == "in":
            mask &= s.isin(v)
        else:
            mask &= {"==": s == v, "!=": s != v, ">": s > v, ">=": s >= v, "<": s < v, "<=": s <= v}[c["op"]]
    return df[mask].reset_index(drop=True)


def _window(df, name, w):
    fn, part, order = w["fn"], w.get("partition", []), w.get("order", [])
    out = df.copy()
    if order:
        out = out.sort_values([c for c, _ in order], ascending=[d == "asc" for _, d in order], kind="mergesort")
    groups = out.groupby(part, sort=False) if part else None
    if fn == "rank":
        out[name] = (groups.cumcount() if groups is not None else pd.Series(range(len(out)), index=out.index)) + 1
    elif fn in {"sum", "mean"}:
        out[name] = groups[w["col"]].transform(fn) if groups is not None else out[w["col"]].agg(fn)
    elif fn == "cumsum":
        out[name] = groups[w["col"]].cumsum() if groups is not None else out[w["col"]].cumsum()
    elif fn == "lag":
        out[name] = groups[w["col"]].shift(1) if groups is not None else out[w["col"]].shift(1)
    return out.sort_index()


def run(program: dict, accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """Проверить и исполнить программу на заданных исходных таблицах."""
    errors = check(program)
    if errors:
        raise ADSLError(errors)
    t = {"accidents": accidents.copy(), "population": population.copy()}
    for step in program["steps"]:
        (kind, a), = step.items()
        src = t[a.get("table", a.get("left"))]
        if kind == "filter":
            res = _filter(src, a["where"])
        elif kind == "group":
            if a.get("by"):
                named = {k: pd.NamedAgg(column=col, aggfunc=fn) for k, (fn, col) in a["agg"].items()}
                res = src.groupby(a["by"], as_index=False).agg(**named)
            else:  # итог по всей таблице — одна строка
                res = pd.DataFrame({k: [src[col].agg(fn)] for k, (fn, col) in a["agg"].items()})
        elif kind == "join":
            how = a.get("how", "inner")
            res = src.merge(t[a["right"]], how="cross") if how == "cross" else src.merge(t[a["right"]], on=a["on"], how=how)
        elif kind == "derive":
            res = src.copy()
            for name, expr in a["cols"].items():
                res[name] = _eval(res, expr)
        elif kind == "window":
            res = src
            for name, w in a["cols"].items():
                res = _window(res, name, w)
        elif kind == "select":
            items = [(i, i) if isinstance(i, str) else (i["col"], i.get("as", i["col"])) for i in a["columns"]]
            res = src[[c for c, _ in items]].rename(columns=dict(items))
        t[a["as"]] = res.reset_index(drop=True)
    out = program["output"]
    df = t[out["table"]]
    if out.get("sort"):
        df = df.sort_values([c for c, _ in out["sort"]], ascending=[d == "asc" for _, d in out["sort"]], kind="mergesort")
    if out.get("columns"):
        df = df[out["columns"]]
    if out.get("limit"):
        df = df.head(out["limit"])
    return df.reset_index(drop=True)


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
