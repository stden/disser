import pandas as pd

YEAR = 2023
COLS = ["region", "dead_per_100k"]


def solve(accidents, population):
    acc = accidents[accidents["year"] == YEAR]
    dead = (pd.to_numeric(acc["dead"], errors="coerce").fillna(0)
            .groupby(acc["region"]).sum())

    pop = population[population["year"] == YEAR].copy()
    pop["population"] = pd.to_numeric(pop["population"], errors="coerce")
    pop = pop.dropna(subset=["population"])
    pop = pop[pop["population"] > 0].drop_duplicates("region", keep="first")
    if pop.empty:
        return pd.DataFrame(columns=COLS)

    df = pop[["region", "population"]].copy()
    df["dead"] = df["region"].map(dead).fillna(0)
    df["dead_per_100k"] = df["dead"] / df["population"] * 100000
    mean = df["dead_per_100k"].mean()
    res = df[df["dead_per_100k"] > mean][COLS]
    res = res.sort_values(["dead_per_100k", "region"], ascending=[False, True])
    return res.reset_index(drop=True)
