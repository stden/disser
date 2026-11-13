import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["year"].between(2022, 2023)]
    g = df.groupby("category", as_index=False).agg(
        acc=("accidents", "sum"), inj=("injured", "sum"))
    g = g[g["acc"] >= 100].copy()
    g["injured_per_accident"] = (g["inj"] / g["acc"]).round(2)
    g = g.sort_values(["injured_per_accident", "category"],
                      ascending=[False, True])
    return g[["category", "injured_per_accident"]].reset_index(drop=True)
