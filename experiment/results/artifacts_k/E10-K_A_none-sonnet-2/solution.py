import pandas as pd

YEAR = 2023
LARGE_POP = 1_000_000  # «крупный регион» — население не менее 1 млн
PER = 100_000


def solve(accidents, population):
    a = accidents
    # зима 2023: декабрь 2022 + январь–февраль 2023
    m = ((a["year"] == YEAR) & a["month"].isin([1, 2])) | ((a["year"] == YEAR - 1) & (a["month"] == 12))
    s = a[m].groupby("region", as_index=False)["accidents"].sum()
    pop = population[population["year"] == YEAR][["region", "population"]].dropna()
    pop = pop[pop["population"] >= LARGE_POP]
    d = pop.merge(s, on="region", how="left").fillna({"accidents": 0})
    d["accident_rate"] = d["accidents"] / d["population"] * PER
    return d[["region", "accident_rate"]].sort_values("accident_rate", ascending=False).reset_index(drop=True)
