import pandas as pd

YEAR = 2023


def solve(accidents, population):
    """Регионы, где социальный риск (погибшие на 100 тыс. населения) в 2023
    выше, чем в среднем по стране (суммарно погибшие / суммарное население)."""
    pop = population[population["year"] == YEAR].dropna(subset=["population"])
    pop = pop[pop["population"] > 0].groupby("region", as_index=False)["population"].sum()
    dead = (accidents[accidents["year"] == YEAR]
            .groupby("region", as_index=False)["dead"].sum())
    # регионы без ДТП в таблице отсутствуют -> 0 погибших; регионы без населения исключаются
    df = pop.merge(dead, on="region", how="left")
    df["dead"] = df["dead"].fillna(0)
    if df.empty:
        return pd.DataFrame(columns=["region", "social_risk"])
    df["social_risk"] = df["dead"] / df["population"] * 100000
    country = df["dead"].sum() / df["population"].sum() * 100000
    res = df[df["social_risk"] > country][["region", "social_risk"]]
    return res.sort_values("social_risk", ascending=False).reset_index(drop=True)
