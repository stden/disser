import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    years = sorted(df["year"].dropna().unique())
    tot = df.groupby(["year", "month"])["accidents"].sum()
    idx = pd.MultiIndex.from_product([years, range(1, 13)], names=["year", "month"])
    tot = tot.reindex(idx, fill_value=0)
    avg = tot.groupby("month").mean()
    res = avg / avg.mean()
    return pd.DataFrame({"month": res.index.astype(int),
                         "seasonal_index": res.round(3).values})
