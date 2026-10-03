from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

YEAR = 2023
COLS = ["region", "dead_per_100k"]


def _round2(x):
    return float(Decimal(repr(float(x))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def solve(accidents, population):
    a = accidents.copy()
    p = population.copy()
    a["region"] = a["region"].astype(str).str.strip()
    p["region"] = p["region"].astype(str).str.strip()
    a["year"] = pd.to_numeric(a["year"], errors="coerce")
    p["year"] = pd.to_numeric(p["year"], errors="coerce")
    a["dead"] = pd.to_numeric(a["dead"], errors="coerce").fillna(0)
    p["population"] = pd.to_numeric(p["population"], errors="coerce")

    a = a[a["year"] == YEAR]
    dead = a.groupby("region", as_index=False)["dead"].sum()

    p = p[(p["year"] == YEAR) & p["population"].notna()]
    p = p.drop_duplicates("region", keep="first")[["region", "population"]]
    p = p[p["population"] > 0]

    m = dead.merge(p, on="region", how="inner")
    if m.empty:
        return pd.DataFrame({c: [] for c in COLS})
    m["dead_per_100k"] = [_round2(d / n * 100000) for d, n in zip(m["dead"], m["population"])]
    m = m.sort_values(["dead_per_100k", "region"], ascending=[False, True], kind="mergesort")
    return m[COLS].head(5).reset_index(drop=True)
