import pandas as pd


def solve(accidents, population):
    """
    Calculates accident rate (ДТП на 100 тыс. населения) for large regions in winter 2023.

    Winter period consists of months 1, 2, and 12 of the same year.
    Large region has population >= 1 million in the corresponding year.

    Args:
        accidents: DataFrame with columns: region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns: region, year, population

    Returns:
        DataFrame with columns: region, accident_rate
        Sorted by accident_rate descending, then by region name alphabetically
    """

    # Filter for winter 2023 (months 1, 2, 12 in year 2023)
    winter_months = [1, 2, 12]
    winter_2023 = accidents[
        (accidents['year'] == 2023) &
        (accidents['month'].isin(winter_months))
    ].copy()

    # Group by region and sum accidents
    accidents_by_region = winter_2023.groupby('region')['accidents'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_accidents']

    # Filter population for 2023
    population_2023 = population[population['year'] == 2023].copy()
    population_2023.columns = ['region', 'year', 'population']

    # Filter for large regions (population >= 1,000,000)
    large_regions = population_2023[population_2023['population'] >= 1_000_000].copy()

    # Merge accidents and population
    result = accidents_by_region.merge(
        large_regions[['region', 'population']],
        on='region',
        how='inner'
    )

    # Calculate accident rate: (accidents / population) * 100,000
    result['accident_rate'] = (result['total_accidents'] / result['population'] * 100_000).round(2)

    # Select required columns and sort
    result = result[['region', 'accident_rate']].copy()
    # Sort by accident_rate descending, then by region name alphabetically
    result = result.sort_values(
        by=['accident_rate', 'region'],
        ascending=[False, True]
    ).reset_index(drop=True)

    return result
