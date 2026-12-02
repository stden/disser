import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    years = df["year"].dropna().unique()
    piv = df.groupby(["year", "month"])["accidents"].sum().unstack("month")
    # отсутствующие сочетания год-месяц означают 0 ДТП
    piv = piv.reindex(index=years, columns=range(1, 13)).fillna(0)
    avg = piv.mean(axis=0)
    idx = avg / avg.mean()
    return pd.DataFrame({"month": list(range(1, 13)),
                         "seasonal_index": idx.round(3).values})
