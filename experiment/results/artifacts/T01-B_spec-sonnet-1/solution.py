import pandas as pd

YEAR = 2023


def solve(accidents, population):
    df = accidents.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[(df["year"] == YEAR) & df["region"].notna()].copy()
    for c in ("accidents", "dead"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    out = df.groupby("region", as_index=False)[["accidents", "dead"]].sum()
    out["accidents"] = out["accidents"].astype("int64")
    out["dead"] = out["dead"].astype("int64")
    out = out.sort_values(["accidents", "region"], ascending=[False, True])
    return out[["region", "accidents", "dead"]].reset_index(drop=True)
