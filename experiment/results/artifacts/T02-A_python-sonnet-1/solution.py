import pandas as pd


def solve(accidents, population):
    acc = accidents[accidents["year"] == 2023]
    dead = acc.groupby("region", as_index=False)["dead"].sum()
    pop = population[(population["year"] == 2023) & population["population"].notna()
                     & (population["population"] > 0)]
    pop = pop.groupby("region", as_index=False)["population"].last()
    df = dead.merge(pop, on="region", how="inner")
    df["dead_per_100k"] = (df["dead"] / df["population"] * 100000).round(2)
    df = df.sort_values(["dead_per_100k", "region"], ascending=[False, True]).head(5)
    return df[["region", "dead_per_100k"]].reset_index(drop=True)
