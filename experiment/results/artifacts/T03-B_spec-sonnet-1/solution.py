from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

COLUMNS = ["region", "severity_index"]


def _round1(dead, injured):
    value = Decimal(int(dead)) * 100 / Decimal(int(dead) + int(injured))
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def solve(accidents, population):
    df = accidents[["region", "dead", "injured"]].copy()
    df = df[df["region"].notna()]
    for col in ("dead", "injured"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    sums = df.groupby("region", sort=True)[["dead", "injured"]].sum()
    sums = sums[(sums["dead"] + sums["injured"]) > 0]
    rows = [(r, _round1(d, i)) for r, d, i in zip(sums.index, sums["dead"], sums["injured"])]
    return pd.DataFrame(rows, columns=COLUMNS).reset_index(drop=True)
