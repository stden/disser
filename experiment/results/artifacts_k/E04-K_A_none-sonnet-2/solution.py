import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    seasons = {"severity_summer": [6, 7, 8], "severity_winter": [12, 1, 2]}
    res = pd.DataFrame({"region": sorted(a["region"].unique())})
    for col, months in seasons.items():
        s = a[a["month"].isin(months)].groupby("region")[["dead", "injured"]].sum()
        total = s["dead"] + s["injured"]
        sev = (s["dead"] / total.where(total > 0) * 100).round(2)
        res[col] = res["region"].map(sev)
    return res
