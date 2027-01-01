import pandas as pd


def solve(accidents, population):
    df = accidents[["region", "month", "dead", "year"]].copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[(df["year"] == 2023) & df["region"].notna()].copy()
    if df.empty:
        return pd.DataFrame({"region": pd.Series(dtype=object),
                             "months_with_deaths": pd.Series(dtype="int64")})
    df["dead"] = pd.to_numeric(df["dead"], errors="coerce").fillna(0)
    monthly = df.groupby(["region", "month"], as_index=False)["dead"].sum()
    monthly["flag"] = (monthly["dead"] > 0).astype(int)
    res = df[["region"]].drop_duplicates().merge(
        monthly.groupby("region", as_index=False)["flag"].sum(), on="region", how="left")
    res["months_with_deaths"] = res["flag"].fillna(0).astype("int64")
    return (res[["region", "months_with_deaths"]]
            .sort_values("region").reset_index(drop=True))
