import pandas as pd

YEAR = 2023


def solve(accidents, population):
    pop = population[population["year"] == YEAR].groupby("region", as_index=False)["population"].sum()
    pop = pop[pop["population"].notna() & (pop["population"] > 0)]
    dead = accidents[accidents["year"] == YEAR].groupby("region", as_index=False)["dead"].sum()
    df = pop.merge(dead, on="region", how="left")
    df["dead"] = df["dead"].fillna(0)
    country = df["dead"].sum() / df["population"].sum() * 100000
    df["social_risk_raw"] = df["dead"] / df["population"] * 100000
    res = df[df["social_risk_raw"] > country].copy()
    res["social_risk"] = res["social_risk_raw"].round(2)
    res = res.sort_values(["social_risk_raw", "region"], ascending=[False, True])
    return res[["region", "social_risk"]].reset_index(drop=True)
