from decimal import Decimal, ROUND_HALF_UP

import pandas as pd


def _round1(x):
    return float(Decimal(repr(float(x))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def solve(accidents, population):
    df = accidents[["region", "year", "accidents"]].copy()
    df["region"] = df["region"].astype("string").str.strip()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce")
    df = df.dropna(subset=["region", "year"])
    df["year"] = df["year"].astype(int)
    df = df[df["year"].isin([2022, 2023])]
    pivot = df.groupby(["region", "year"])["accidents"].sum().unstack("year")
    rows = []
    if 2022 in pivot.columns and 2023 in pivot.columns:
        for region, r in pivot.sort_index().iterrows():
            a22, a23 = r[2022], r[2023]
            if pd.isna(a22) or pd.isna(a23) or a22 == 0:
                continue
            rows.append((str(region), _round1((a23 - a22) / a22 * 100)))
    return pd.DataFrame(rows, columns=["region", "change_pct"])
