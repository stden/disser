import pandas as pd


def solve(accidents, population):
    a = accidents[(accidents["year"] == 2023) & accidents["month"].isin([1, 2, 12])]
    acc = a.groupby("region", as_index=False)["accidents"].sum()
    pop = population[population["year"] == 2023].groupby("region", as_index=False)["population"].sum()
    pop = pop[pop["population"] >= 1_000_000]
    d = acc.merge(pop, on="region", how="inner")
    d["accident_rate"] = (d["accidents"] / d["population"] * 100000).round(2)
    d = d.sort_values(["accident_rate", "region"], ascending=[False, True])
    return d[["region", "accident_rate"]].reset_index(drop=True)
