"""ADSL: схема исходных таблиц, константы языка и статический валидатор программ."""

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
