import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    dead = a.groupby("region", as_index=False)["dead"].sum()
    pop = population[population["year"] == 2023].groupby("region", as_index=False)["population"].sum()
    df = dead.merge(pop, on="region", how="inner")
    df = df[df["population"] > 0].copy()
    df["social_risk"] = df["dead"] / df["population"] * 100000
    df = df.sort_values(["social_risk", "region"], ascending=[False, True]).head(5)
    return df[["region", "social_risk"]].reset_index(drop=True)
