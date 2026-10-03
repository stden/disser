import pandas as pd


def solve(accidents, population):
    year = 2023
    pop = population[population["year"] == year]
    pop = pop.dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].first()
    pop = pop[pop["population"] >= 1_000_000]
    acc = accidents[accidents["year"] == year]
    acc = acc.groupby("region", as_index=False)["accidents"].sum()
    df = pop.merge(acc, on="region", how="left")
    df["accidents"] = df["accidents"].fillna(0)
    df["accident_rate"] = (df["accidents"] / df["population"] * 100000).round(2)
    df = df.sort_values(["accident_rate", "region"], ascending=[False, True])
    return df[["region", "accident_rate"]].reset_index(drop=True)
