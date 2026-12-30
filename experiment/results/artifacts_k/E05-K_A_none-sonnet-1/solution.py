import pandas as pd


def solve(accidents, population):
    # социальный риск = погибшие на 100 тыс. населения
    dead = accidents.groupby(["region", "year"], as_index=False)["dead"].sum()
    pop = population.drop_duplicates(["region", "year"])
    d = dead.merge(pop, on=["region", "year"], how="inner")
    d = d[d["population"] > 0].copy()
    d["risk"] = d["dead"] / d["population"] * 100000
    p = d.pivot(index="region", columns="year", values="risk")
    if 2022 not in p.columns or 2023 not in p.columns:
        return pd.DataFrame({"region": [], "change_pct": []})
    p = p[[2022, 2023]].dropna()
    p = p[p[2022] > 0]
    res = ((p[2023] - p[2022]) / p[2022] * 100).round(2)
    return res.rename("change_pct").reset_index()[["region", "change_pct"]]
