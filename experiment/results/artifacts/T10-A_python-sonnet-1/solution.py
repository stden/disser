import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    m = a.groupby("month")["dead"].sum().reindex(range(1, 13), fill_value=0)
    return pd.DataFrame({"month": m.index.astype(int),
                         "dead_cumulative": m.cumsum().values}).reset_index(drop=True)
