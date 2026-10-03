import numpy as np
import pandas as pd


def solve(accidents, population):
    df = accidents[["year", "month", "accidents"]].copy()
    for c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["year", "month"])
    df = df[df["month"].between(1, 12)]
    df["accidents"] = df["accidents"].fillna(0)
    months = list(range(1, 13))
    if df.empty:
        return pd.DataFrame({"month": months, "seasonal_index": [np.nan] * 12})
    df["month"] = df["month"].astype(int)
    piv = df.pivot_table(index="year", columns="month", values="accidents",
                         aggfunc="sum", fill_value=0)
    piv = piv.reindex(columns=months, fill_value=0)
    means = piv.mean(axis=0)
    total = means.mean()
    if total == 0:
        idx = [np.nan] * 12
    else:
        idx = (means / total).round(3).tolist()
    return pd.DataFrame({"month": months, "seasonal_index": idx})
