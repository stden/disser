import numpy as np
import pandas as pd


def solve(accidents, population=None):
    df = accidents[["year", "month", "accidents"]].copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["month"] = pd.to_numeric(df["month"], errors="coerce")
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    df = df.dropna(subset=["year", "month"])
    df = df[df["month"].between(1, 12)]
    months = list(range(1, 13))
    if df.empty:
        return pd.DataFrame({"month": months, "seasonal_index": [np.nan] * 12})
    df["month"] = df["month"].astype(int)
    tab = df.groupby(["year", "month"])["accidents"].sum().unstack("month")
    tab = tab.reindex(columns=months).fillna(0)
    means = tab.mean(axis=0)
    overall = means.mean()
    if overall == 0:
        idx = pd.Series(np.nan, index=months)
    else:
        idx = means / overall
    return pd.DataFrame({"month": months,
                         "seasonal_index": idx.round(3).to_numpy(dtype=float)})
