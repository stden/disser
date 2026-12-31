from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

COLS = ["region", "change_pct"]


def solve(accidents, population):
    df = accidents[["region", "year", "accidents"]].copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["region", "year", "accidents"])
    df["region"] = df["region"].astype(str).str.strip()
    df = df[df["year"].isin([2022, 2023])]
    if df.empty:
        return pd.DataFrame(columns=COLS)
    p = df.groupby(["region", "year"])["accidents"].sum().unstack("year")
    if 2022 not in p.columns or 2023 not in p.columns:
        return pd.DataFrame(columns=COLS)
    p = p.dropna(subset=[2022, 2023])
    p = p[p[2022] != 0]
    rows = []
    for region, r in p.sort_index().iterrows():
        v = (Decimal(str(r[2023])) - Decimal(str(r[2022]))) / Decimal(str(r[2022])) * 100
        v = float(v.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) + 0.0
        rows.append((region, v))
    return pd.DataFrame(rows, columns=COLS)
