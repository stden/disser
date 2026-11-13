import pandas as pd


def solve(accidents, population):
    """
    Find the 3 regions with the highest accident rate for each year.

    Args:
        accidents: DataFrame with columns [region, year, month, category, severity, accidents, dead, injured]
        population: DataFrame with columns [region, year, population]

    Returns:
        DataFrame with columns [year, region, accident_rate]
    """

    # Group accidents by year and region, sum total accidents
    accidents_by_region_year = (accidents
        .groupby(['year', 'region'])['accidents']
        .sum()
        .reset_index()
        .rename(columns={'accidents': 'total_accidents'}))

    # Merge with population data
    merged = accidents_by_region_year.merge(
        population,
        on=['year', 'region'],
        how='left'
    )

    # Calculate accident rate (accidents per capita)
    merged['accident_rate'] = merged['total_accidents'] / merged['population']

    # For each year, get top 3 regions by accident_rate
    result = (merged
        .sort_values(['year', 'accident_rate'], ascending=[True, False])
        .groupby('year')
        .head(3)
        .reset_index(drop=True))

    # Select only required columns
    result = result[['year', 'region', 'accident_rate']]

    return result
