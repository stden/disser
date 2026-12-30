import pandas as pd

COLS = ["year", "region", "rank"]


def solve(accidents, population):
    df = accidents[["region", "year", "accidents"]].copy()
    df = df.dropna(subset=["region", "year"])
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    if df.empty:
        return pd.DataFrame(
            {"year": pd.Series(dtype="int64"), "region": pd.Series(dtype="object"), "rank": pd.Series(dtype="int64")}
        )
    df["year"] = df["year"].astype(int)
    g = df.groupby(["year", "region"], as_index=False)["accidents"].sum()
    g = g.sort_values(["year", "accidents", "region"], ascending=[True, False, True], kind="mergesort")
    g["rank"] = g.groupby("year").cumcount() + 1
    g = g[g["rank"] <= 3].sort_values(["year", "rank"])
    return g[COLS].reset_index(drop=True)
