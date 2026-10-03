import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["month"].isin([6, 7, 8])]
    g = df.groupby("category", as_index=False)[["dead", "injured"]].sum()
    tot = g["dead"] + g["injured"]
    g["severity"] = (g["dead"] / tot.where(tot > 0) * 100).round(2)
    return g[["category", "severity"]].sort_values("category").reset_index(drop=True)
