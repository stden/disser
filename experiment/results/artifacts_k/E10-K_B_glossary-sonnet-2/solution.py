import pandas as pd


def solve(accidents, population):
    pop = population[population["year"] == 2023]
    pop = pop.dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].first()
    pop = pop[pop["population"] >= 1_000_000]
    a = accidents[(accidents["year"] == 2023) & accidents["month"].isin([1, 2, 12])]
    s = a.groupby("region", as_index=False)["accidents"].sum()
    df = pop.merge(s, on="region", how="left")
    df["accidents"] = df["accidents"].fillna(0)
    df["accident_rate"] = (df["accidents"] / df["population"] * 100000).round(2)
    df = df.sort_values(["accident_rate", "region"], ascending=[False, True])
    return df[["region", "accident_rate"]].reset_index(drop=True)
