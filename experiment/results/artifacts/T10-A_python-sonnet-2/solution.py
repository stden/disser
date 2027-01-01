import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["year"] == 2023]
    m = df.groupby("month")["dead"].sum().reindex(range(1, 13), fill_value=0)
    out = pd.DataFrame({"month": m.index.astype(int),
                        "dead_cumulative": m.cumsum().values})
    return out.reset_index(drop=True)
