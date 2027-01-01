import pandas as pd


def solve(accidents, population):
    acc = accidents[accidents["year"] == 2023]
    acc = acc.groupby("region", as_index=False)["accidents"].sum()
    pop = population[population["year"] == 2023]
    pop = pop.groupby("region", as_index=False)["population"].sum()
    pop = pop[pop["population"] >= 1_000_000]
    df = pop.merge(acc, on="region", how="left")
    df["accidents"] = df["accidents"].fillna(0)
    df["accident_rate"] = (df["accidents"] / df["population"] * 100000).round(2)
    df = df.sort_values(["accident_rate", "region"], ascending=[False, True])
    return df[["region", "accident_rate"]].reset_index(drop=True)
