import pandas as pd

YEAR = 2023
LARGE_POPULATION = 1_000_000  # «крупный» регион: население не менее 1 млн
PER = 100_000


def solve(accidents, population):
    acc = accidents[accidents["year"] == YEAR]
    acc = acc.groupby("region", as_index=False)["accidents"].sum()
    pop = population[population["year"] == YEAR]
    pop = pop.groupby("region", as_index=False)["population"].max()
    pop = pop[pop["population"] >= LARGE_POPULATION]
    df = pop.merge(acc, on="region", how="left")
    df["accidents"] = df["accidents"].fillna(0)
    df["accident_rate"] = df["accidents"] / df["population"] * PER
    return (df[["region", "accident_rate"]]
            .sort_values("accident_rate", ascending=False)
            .reset_index(drop=True))
