import pandas as pd


def solve(accidents, population):
    """Тяжесть последствий = погибшие на 100 пострадавших (погибшие + раненые).
    Лето: месяцы 6-8, зима: месяцы 12, 1, 2 — все в пределах календарного 2023 года."""
    df = accidents[accidents["year"] == 2023].copy()
    df["dead"] = pd.to_numeric(df["dead"], errors="coerce").fillna(0)
    df["injured"] = pd.to_numeric(df["injured"], errors="coerce").fillna(0)

    def sev(months):
        g = df[df["month"].isin(months)].groupby("region")[["dead", "injured"]].sum()
        tot = g["dead"] + g["injured"]
        return (g["dead"] / tot.where(tot > 0) * 100).round(2)

    regions = pd.Index(sorted(accidents["region"].dropna().unique()), name="region")
    res = pd.DataFrame(index=regions)
    res["severity_summer"] = sev([6, 7, 8])
    res["severity_winter"] = sev([12, 1, 2])
    res = res.reset_index()
    return res[["region", "severity_summer", "severity_winter"]]
