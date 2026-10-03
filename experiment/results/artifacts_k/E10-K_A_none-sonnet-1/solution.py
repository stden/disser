import pandas as pd

YEAR = 2023
WINTER = (12, 1, 2)
LARGE = 1_000_000  # крупный регион: население >= 1 млн в расчётном году


def solve(accidents, population):
    pop = population[population["year"] == YEAR].dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].sum()
    pop = pop[pop["population"] >= LARGE]
    a = accidents[(accidents["year"] == YEAR) & accidents["month"].isin(WINTER)]
    a = a.groupby("region", as_index=False)["accidents"].sum()
    df = pop.merge(a, on="region", how="left").fillna({"accidents": 0})
    df["accident_rate"] = df["accidents"] / df["population"] * 100_000
    return (df[["region", "accident_rate"]]
            .sort_values("accident_rate", ascending=False)
            .reset_index(drop=True))
