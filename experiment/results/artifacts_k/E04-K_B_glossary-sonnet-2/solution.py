import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    regions = sorted(a["region"].unique())

    def sev(months):
        g = a[a["month"].isin(months)].groupby("region")[["dead", "injured"]].sum()
        g = g.reindex(regions).fillna(0)
        tot = g["dead"] + g["injured"]
        return (g["dead"] / tot.where(tot > 0) * 100).fillna(0).round(1)

    out = pd.DataFrame({"region": regions,
                        "severity_summer": sev([6, 7, 8]).values,
                        "severity_winter": sev([1, 2, 12]).values})
    return out.reset_index(drop=True)
