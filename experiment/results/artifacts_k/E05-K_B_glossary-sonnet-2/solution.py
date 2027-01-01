import pandas as pd


def solve(accidents, population):
    acc = accidents[accidents["year"].isin([2022, 2023])]
    dead = acc.groupby(["region", "year"], as_index=False)["dead"].sum()
    pop = population.dropna(subset=["population"])
    pop = pop[pop["population"] > 0].groupby(["region", "year"], as_index=False)["population"].first()
    m = pop[pop["year"].isin([2022, 2023])].merge(dead, on=["region", "year"], how="left")
    m["dead"] = m["dead"].fillna(0)
    m["risk"] = m["dead"] / m["population"] * 100000
    p = m.pivot(index="region", columns="year", values="risk")
    if 2022 not in p.columns or 2023 not in p.columns:
        return pd.DataFrame(columns=["region", "change_pct"])
    p = p.dropna(subset=[2022, 2023])
    p = p[p[2022] != 0]
    out = ((p[2023] - p[2022]) / p[2022] * 100).round(1).rename("change_pct").reset_index()
    return out.sort_values("region").reset_index(drop=True)[["region", "change_pct"]]
