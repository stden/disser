import pandas as pd


def solve(accidents, population):
    """
    Calculate accident rate for winter 2023 in large regions.

    Parameters:
    - accidents: DataFrame with columns region, year, month, accidents, etc.
    - population: DataFrame with columns region, year, population

    Returns:
    - DataFrame with columns: region, accident_rate
    """

    # Winter months: January (1), February (2), December (12)
    winter_months = [1, 2, 12]

    # Filter accidents for winter 2023
    winter_2023 = accidents[
        (accidents['year'] == 2023) &
        (accidents['month'].isin(winter_months))
    ]

    # Sum accidents by region
    accidents_by_region = winter_2023.groupby('region')['accidents'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_accidents']

    # Get population for 2023
    pop_2023 = population[population['year'] == 2023].copy()

    # Filter for large regions (population >= 1M)
    large_regions = pop_2023[pop_2023['population'] >= 1_000_000].copy()

    # Merge accidents with population
    result = accidents_by_region.merge(
        large_regions[['region', 'population']],
        on='region',
        how='inner'
    )

    # Calculate accident rate: accidents per 100k population
    result['accident_rate'] = (result['total_accidents'] / result['population'] * 100_000).round(2)

    # Select and sort output
    result = result[['region', 'accident_rate']]
    result = result.sort_values(['accident_rate', 'region'], ascending=[False, True])

    return result.reset_index(drop=True)
