import pandas as pd


def solve(accidents, population):
    """
    Calculate social risk (deaths per 100k population) for 2023 by region.
    Returns top 5 regions with highest social risk.
    """
    # Filter data for 2023
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Sum deaths by region for 2023
    deaths_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    deaths_by_region.columns = ['region', 'dead']

    # Get population by region for 2023
    pop_by_region = population_2023[['region', 'population']].copy()

    # Merge deaths and population
    merged = deaths_by_region.merge(pop_by_region, on='region', how='inner')

    # Calculate social risk: deaths per 100k population
    merged['social_risk'] = (merged['dead'] / merged['population'] * 100000).round(2)

    # Sort by social risk (descending), then by region name (ascending) for ties
    merged = merged.sort_values(['social_risk', 'region'], ascending=[False, True])

    # Return top 5 regions with required columns
    result = merged[['region', 'social_risk']].head(5)

    return result
