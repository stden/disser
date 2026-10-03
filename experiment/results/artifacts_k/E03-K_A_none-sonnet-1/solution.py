import pandas as pd

YEAR = 2023
MIN_POPULATION = 1_000_000  # «крупный» регион: население не менее 1 млн
PER = 100_000               # ДТП на 100 тыс. населения


def solve(accidents, population):
    acc = accidents[accidents["year"] == YEAR].groupby("region", as_index=False)["accidents"].sum()
    pop = population[population["year"] == YEAR].dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].max()
    df = acc.merge(pop, on="region", how="inner")
    df = df[df["population"] >= MIN_POPULATION].copy()
    df["accident_rate"] = df["accidents"] / df["population"] * PER
    return (df[["region", "accident_rate"]]
            .sort_values("accident_rate", ascending=False)
            .reset_index(drop=True))
