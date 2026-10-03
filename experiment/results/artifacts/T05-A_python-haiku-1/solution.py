import pandas as pd


def solve(accidents, population):
    """
    Calculate the share of each accident category in the total accidents per region for 2023.

    Args:
        accidents: DataFrame with columns region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns region, year, population

    Returns:
        DataFrame with columns region, category, share_pct
    """
    # Filter data for year 2023
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Group by region and category, sum the accidents
    grouped = df_2023.groupby(['region', 'category'])['accidents'].sum().reset_index()

    # Calculate total accidents per region
    total_by_region = grouped.groupby('region')['accidents'].sum().reset_index()
    total_by_region.columns = ['region', 'total_accidents']

    # Merge to get total for each row
    grouped = grouped.merge(total_by_region, on='region')

    # Calculate share percentage
    grouped['share_pct'] = (grouped['accidents'] / grouped['total_accidents'] * 100).round(1)

    # Select required columns
    result = grouped[['region', 'category', 'share_pct']]

    return result
