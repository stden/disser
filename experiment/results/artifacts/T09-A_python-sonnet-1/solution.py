import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    g = df.groupby(["year", "region"], as_index=False)["accidents"].sum()
    g = g.sort_values(["year", "accidents", "region"], ascending=[True, False, True])
    g["rank"] = g.groupby("year").cumcount() + 1
    res = g[g["rank"] <= 3][["year", "region", "rank"]]
    return res.sort_values(["year", "rank"]).reset_index(drop=True)
