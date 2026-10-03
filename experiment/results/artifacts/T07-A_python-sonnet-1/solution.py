import pandas as pd


def solve(accidents, population):
    pop = population[population["year"] == 2023].dropna(subset=["population"])
    pop = pop[pop["population"] > 0]
    pop = pop.groupby("region", as_index=False)["population"].first()
    dead = (accidents[accidents["year"] == 2023]
            .groupby("region", as_index=False)["dead"].sum())
    df = pop.merge(dead, on="region", how="left")
    df["dead"] = df["dead"].fillna(0)
    df["dead_per_100k"] = df["dead"] / df["population"] * 100000
    res = df[df["dead_per_100k"] > df["dead_per_100k"].mean()]
    return (res[["region", "dead_per_100k"]]
            .sort_values("dead_per_100k", ascending=False)
            .reset_index(drop=True))
