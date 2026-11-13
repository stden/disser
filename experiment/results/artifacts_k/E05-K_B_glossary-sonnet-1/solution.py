import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"].isin([2022, 2023])]
    dead = a.groupby(["region", "year"], as_index=False)["dead"].sum()
    pop = population[population["year"].isin([2022, 2023])]
    pop = pop.dropna(subset=["population"])
    pop = pop[pop["population"] > 0].drop_duplicates(["region", "year"])
    d = pop.merge(dead, on=["region", "year"], how="left")
    d["dead"] = d["dead"].fillna(0)
    d["risk"] = d["dead"] / d["population"] * 100000
    w = d.pivot(index="region", columns="year", values="risk")
    if 2022 not in w.columns or 2023 not in w.columns:
        return pd.DataFrame(columns=["region", "change_pct"])
    w = w.dropna(subset=[2022, 2023])
    w = w[w[2022] != 0]
    w["change_pct"] = ((w[2023] / w[2022] - 1) * 100).round(1)
    return (w.reset_index()[["region", "change_pct"]]
            .sort_values("region").reset_index(drop=True))
