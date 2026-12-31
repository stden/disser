import pandas as pd


def solve(accidents, population, year=2023):
    a = accidents[accidents["year"] == year]
    dead = a.groupby("region", as_index=False)["dead"].sum()
    p = population[population["year"] == year].dropna(subset=["population"])
    p = p.groupby("region", as_index=False)["population"].last()
    p = p[p["population"] > 0]
    m = dead.merge(p, on="region", how="inner")
    m["dead_per_100k"] = (m["dead"] / m["population"] * 100000).round(2)
    m = m.sort_values(["dead_per_100k", "region"], ascending=[False, True]).head(5)
    return m[["region", "dead_per_100k"]].reset_index(drop=True)
