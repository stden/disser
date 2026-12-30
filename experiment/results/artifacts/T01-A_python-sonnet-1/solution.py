import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["year"] == 2023]
    res = (df.groupby("region", as_index=False)[["accidents", "dead"]].sum()
           .sort_values(["accidents", "region"], ascending=[False, True])
           .reset_index(drop=True))
    return res[["region", "accidents", "dead"]]
