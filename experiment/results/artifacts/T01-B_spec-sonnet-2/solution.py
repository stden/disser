import pandas as pd

YEAR = 2023
COLS = ["region", "accidents", "dead"]


def solve(accidents, population):
    df = accidents[["region", "year", "accidents", "dead"]].copy()
    for c in ("year", "accidents", "dead"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["accidents"] = df["accidents"].fillna(0)
    df["dead"] = df["dead"].fillna(0)
    df = df[(df["year"] == YEAR) & df["region"].notna()]
    if df.empty:
        return pd.DataFrame({"region": pd.Series(dtype=object),
                             "accidents": pd.Series(dtype="int64"),
                             "dead": pd.Series(dtype="int64")})
    res = df.groupby("region", as_index=False)[["accidents", "dead"]].sum()
    res["accidents"] = res["accidents"].astype("int64")
    res["dead"] = res["dead"].astype("int64")
    res = res.sort_values(["accidents", "region"], ascending=[False, True])
    return res[COLS].reset_index(drop=True)
