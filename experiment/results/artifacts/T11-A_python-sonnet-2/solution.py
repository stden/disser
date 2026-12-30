import pandas as pd


def solve(accidents, population):
    pop = population[population["year"] == 2023].dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].max()
    total_pop = pop["population"].sum()
    acc = accidents[(accidents["year"] == 2023) & accidents["region"].isin(pop["region"])]
    res = acc.groupby("severity", as_index=False)["accidents"].sum()
    res["accidents_per_10k"] = (res["accidents"] / total_pop * 10000).round(3) if total_pop else float("nan")
    return res[["severity", "accidents_per_10k"]].reset_index(drop=True)
