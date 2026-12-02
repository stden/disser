import pandas as pd


def solve(accidents, population):
    """
    Calculate social risk (deaths per 100k population) by region for 2023
    and return the 5 regions with highest risk.

    Args:
        accidents: DataFrame with columns region, year, dead, etc.
        population: DataFrame with columns region, year, population

    Returns:
        DataFrame with columns region, social_risk (top 5 regions by risk)
    """
    # Filter for year 2023
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Aggregate deaths by region for 2023
    deaths_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    deaths_by_region.columns = ['region', 'dead']

    # Merge with population data
    result = deaths_by_region.merge(
        population_2023[['region', 'population']],
        on='region',
        how='left'
    )

    # Calculate social risk: deaths per 100,000 population
    result['social_risk'] = (result['dead'] / result['population']) * 100000

    # Sort by social risk descending and get top 5
    result = result.sort_values('social_risk', ascending=False).head(5)

    # Return only required columns
    return result[['region', 'social_risk']].reset_index(drop=True)
