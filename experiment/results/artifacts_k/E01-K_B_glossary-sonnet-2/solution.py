import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    dead = a.groupby("region", as_index=False)["dead"].sum()
    pop = population[population["year"] == 2023].dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].last()
    pop = pop[pop["population"] > 0]
    d = dead.merge(pop, on="region", how="inner")
    d["social_risk"] = (d["dead"] / d["population"] * 100000).round(2)
    d = d.sort_values(["social_risk", "region"], ascending=[False, True]).head(5)
    return d[["region", "social_risk"]].reset_index(drop=True)
