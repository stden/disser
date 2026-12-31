import pandas as pd


def solve(accidents, population):
    """
    Calculate traffic accident mortality per 100,000 population by region for 2023.

    Args:
        accidents: DataFrame with columns: region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns: region, year, population

    Returns:
        DataFrame with columns: region, dead_per_100k (top 5 regions by mortality, sorted)
    """
    # Filter accidents for 2023 and sum deaths by region
    accidents_2023 = accidents[accidents['year'] == 2023]
    deaths_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    deaths_by_region.columns = ['region', 'dead']

    # Filter population for 2023
    population_2023 = population[population['year'] == 2023][['region', 'population']]

    # Merge deaths and population data
    result = deaths_by_region.merge(population_2023, on='region', how='inner')

    # Calculate mortality per 100,000
    result['dead_per_100k'] = (result['dead'] / result['population'] * 100000).round(2)

    # Sort by dead_per_100k descending, then by region name ascending
    result = result.sort_values(by=['dead_per_100k', 'region'], ascending=[False, True])

    # Select top 5 and keep only required columns
    result = result.head(5)[['region', 'dead_per_100k']]

    return result
