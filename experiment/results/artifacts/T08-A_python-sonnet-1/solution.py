import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    a = a[a["accidents"].fillna(0) > 0]
    dead = a.groupby(["region", "month"])["dead"].sum()
    flag = (dead > 0).groupby(level="region").sum().astype(int)
    res = flag.rename("months_with_deaths").reset_index()
    return res.sort_values("region").reset_index(drop=True)
