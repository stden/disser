import pandas as pd


def solve(accidents, population):
    d = accidents[accidents["year"] == 2023]
    g = d.groupby("region", as_index=False)[["dead", "injured"]].sum()
    tot = g["dead"] + g["injured"]
    g["severity"] = (g["dead"] / tot.where(tot > 0) * 100).fillna(0).round(1)
    g = g.sort_values(["severity", "region"], ascending=[False, True])
    return g[["region", "severity"]].reset_index(drop=True)
