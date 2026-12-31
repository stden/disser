from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

COLS = ["region", "severity_index"]


def _round1(dead, injured):
    ratio = Decimal(int(dead)) * 100 / Decimal(int(dead) + int(injured))
    return float(ratio.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    df = accidents[["region", "dead", "injured"]].copy()
    df = df.dropna(subset=["region"])
    for c in ("dead", "injured"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    g = df.groupby("region", sort=True)[["dead", "injured"]].sum()
    g = g[(g["dead"] + g["injured"]) > 0]
    rows = [(r, _round1(d, i)) for r, d, i in zip(g.index, g["dead"], g["injured"])]
    return pd.DataFrame(rows, columns=COLS)
