import pandas as pd


def solve(accidents, population):
    df = accidents[["year", "month", "dead"]].copy()
    for c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["year", "month"])
    df = df[df["year"] == 2023].copy()
    df["dead"] = df["dead"].fillna(0)
    by_month = df.groupby(df["month"].astype(int))["dead"].sum()
    by_month = by_month.reindex(range(1, 13), fill_value=0)
    return pd.DataFrame({
        "month": list(range(1, 13)),
        "dead_cumulative": by_month.cumsum().astype("int64").values,
    })
