import pandas as pd

YEAR = 2023


def solve(accidents, population):
    pop = population[population["year"] == YEAR].dropna(subset=["population"])
    pop = pop.groupby("region", as_index=False)["population"].sum()
    dead = (accidents[accidents["year"] == YEAR]
            .groupby("region", as_index=False)["dead"].sum())
    df = pop.merge(dead, on="region", how="left").fillna({"dead": 0})
    df = df[df["population"] > 0]
    if df.empty:
        return pd.DataFrame(columns=["region", "social_risk"])
    df["risk"] = df["dead"] / df["population"] * 100000
    country = df["dead"].sum() / df["population"].sum() * 100000
    res = df[df["risk"] > country].copy()
    res["social_risk"] = res["risk"].round(2)
    res = res.sort_values(["social_risk", "region"], ascending=[False, True])
    return res[["region", "social_risk"]].reset_index(drop=True)
