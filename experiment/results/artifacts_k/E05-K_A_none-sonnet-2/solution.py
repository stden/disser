import numpy as np
import pandas as pd


def solve(accidents, population):
    """Социальный риск = погибшие на 100 тыс. населения; изменение 2023 к 2022 в %."""
    dead = (accidents[accidents["year"].isin([2022, 2023])]
            .groupby(["region", "year"])["dead"].sum().unstack("year"))
    pop = (population[population["year"].isin([2022, 2023])]
           .drop_duplicates(["region", "year"])
           .pivot(index="region", columns="year", values="population"))
    for df in (dead, pop):
        for y in (2022, 2023):
            if y not in df.columns:
                df[y] = np.nan
    d = dead.join(pop, lsuffix="_d", rsuffix="_p", how="inner")
    r22 = d["2022_d"] / d["2022_p"] * 1e5
    r23 = d["2023_d"] / d["2023_p"] * 1e5
    res = ((r23 - r22) / r22 * 100).replace([np.inf, -np.inf], np.nan).dropna()
    out = res.rename("change_pct").reset_index()
    out["change_pct"] = out["change_pct"].round(2)
    return out.sort_values("region").reset_index(drop=True)
