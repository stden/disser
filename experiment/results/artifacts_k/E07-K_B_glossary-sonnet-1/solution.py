import pandas as pd


def solve(accidents, population):
    d = accidents[accidents["month"].isin([6, 7, 8])]
    g = d.groupby("category", as_index=False)[["dead", "injured"]].sum()
    tot = g["dead"] + g["injured"]
    g["severity"] = (g["dead"] / tot.where(tot > 0) * 100).fillna(0).round(1)
    return g[["category", "severity"]].sort_values("category").reset_index(drop=True)
