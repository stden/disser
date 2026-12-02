import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    regions = a["region"].dropna().unique()
    d = a[a["dead"].fillna(0) > 0]
    cnt = d.groupby("region")["month"].nunique()
    res = pd.DataFrame({"region": regions})
    res["months_with_deaths"] = res["region"].map(cnt).fillna(0).astype(int)
    return res.sort_values("region").reset_index(drop=True)
