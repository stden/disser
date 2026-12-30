import pandas as pd

def solve(accidents, population):
    """
    Calculate percentage change in accidents from 2022 to 2023 by region.

    Args:
        accidents: DataFrame with columns: region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns: region, year, population (not used)

    Returns:
        DataFrame with columns: region, change_pct (rounded to 1 decimal place)
        Only includes regions with data for both 2022 and 2023 years.
    """

    # Group by region and year, sum the accidents column
    accidents_by_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Pivot to get 2022 and 2023 in separate columns
    pivot = accidents_by_year.pivot(index='region', columns='year', values='accidents')

    # Filter to get only regions with data for both 2022 and 2023
    result = pivot[[2022, 2023]].dropna()

    # Filter out regions where 2022 accidents is 0 (to avoid division by zero)
    result = result[result[2022] != 0]

    # Calculate percentage change
    result['change_pct'] = (result[2023] - result[2022]) / result[2022] * 100

    # Round to 1 decimal place
    result['change_pct'] = result['change_pct'].round(1)

    # Select and rename columns
    result = result[['change_pct']].reset_index()
    result.columns = ['region', 'change_pct']

    # Sort by region (lexicographic order)
    result = result.sort_values('region').reset_index(drop=True)

    return result
