import pandas as pd

YEAR = 2023


def solve(accidents, population):
    a = accidents[accidents["year"] == YEAR]
    dead = a.groupby("region", as_index=False)["dead"].sum()
    pop = population[population["year"] == YEAR].groupby("region", as_index=False)["population"].sum()
    # регионы без населения за год исключаются (риск не определён)
    df = pop[pop["population"] > 0].merge(dead, on="region", how="left")
    df["dead"] = df["dead"].fillna(0)
    # социальный риск: погибшие на 100 тыс. населения
    df["social_risk"] = df["dead"] / df["population"] * 100000
    # средний по стране: суммарно погибшие / суммарное население
    country = df["dead"].sum() / df["population"].sum() * 100000
    res = df[df["social_risk"] > country][["region", "social_risk"]]
    return res.sort_values("social_risk", ascending=False).reset_index(drop=True)
