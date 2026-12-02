"""ADSL: интерпретатор программ на pandas (исполняет только программы, прошедшие валидатор)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from adsl_check import ADSLError, check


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
