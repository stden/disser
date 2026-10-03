import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["month"].isin([6, 7, 8])]
    g = df.groupby("category", as_index=False)[["dead", "injured"]].sum()
    total = g["dead"] + g["injured"]
    g["severity"] = (g["dead"] / total.where(total > 0) * 100).round(2)
    return g[["category", "severity"]].sort_values("severity", ascending=False).reset_index(drop=True)
