import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["year"] == 2023]
    g = df.groupby(["region", "category"], as_index=False)["accidents"].sum()
    total = g.groupby("region")["accidents"].transform("sum")
    g["share_pct"] = (g["accidents"] / total * 100).where(total > 0).round(1)
    return g[["region", "category", "share_pct"]].reset_index(drop=True)
