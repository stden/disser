import pandas as pd


def solve(accidents, population):
    d = accidents[accidents["year"].between(2022, 2023)]
    g = d.groupby("category", as_index=False)[["accidents", "injured"]].sum()
    g = g[g["accidents"] >= 100]
    g["injured_per_accident"] = (g["injured"] / g["accidents"]).round(2)
    g = g.sort_values(["injured_per_accident", "category"], ascending=[False, True])
    return g[["category", "injured_per_accident"]].reset_index(drop=True)
