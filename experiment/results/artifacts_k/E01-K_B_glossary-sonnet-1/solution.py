import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    d = a.groupby("region", as_index=False)["dead"].sum()
    p = population[(population["year"] == 2023) & population["population"].notna()]
    p = p.groupby("region", as_index=False)["population"].sum()
    m = d.merge(p, on="region")
    m = m[m["population"] > 0].copy()
    m["social_risk"] = (m["dead"] / m["population"] * 100000).round(2)
    m = m.sort_values(["social_risk", "region"], ascending=[False, True]).head(5)
    return m[["region", "social_risk"]].reset_index(drop=True)
