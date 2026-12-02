import pandas as pd


def solve(accidents, population):
    acc = accidents.groupby(["region", "year"], as_index=False)["accidents"].sum()
    pop = population.dropna(subset=["population"])
    pop = pop[pop["population"] > 0].groupby(["region", "year"], as_index=False)["population"].first()
    df = acc.merge(pop, on=["region", "year"], how="inner")
    df["accident_rate"] = df["accidents"] / df["population"] * 100000
    df = df.sort_values(["year", "accident_rate", "region"], ascending=[True, False, True])
    df = df.groupby("year", sort=True).head(3).copy()
    df["accident_rate"] = df["accident_rate"].round(2)
    return df[["year", "region", "accident_rate"]].reset_index(drop=True)
