import pandas as pd


def solve(accidents, population):
    """
    Calculate the share of fatal accidents by regions for 2022-2023.

    Args:
        accidents: DataFrame with columns region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns region, year, population

    Returns:
        DataFrame with columns region, fatal_share (share of fatal accidents)
    """
    # Filter for years 2022 and 2023
    df = accidents[(accidents['year'] >= 2022) & (accidents['year'] <= 2023)].copy()

    # Calculate total accidents and fatal accidents by region
    total_accidents_by_region = df.groupby('region')['accidents'].sum()
    fatal_accidents_by_region = df[df['severity'] == 'со смертельным исходом'].groupby('region')['accidents'].sum()

    # Create result dataframe
    result = pd.DataFrame({
        'region': total_accidents_by_region.index,
        'total_accidents': total_accidents_by_region.values,
        'fatal_accidents': fatal_accidents_by_region.reindex(total_accidents_by_region.index).fillna(0).values
    })

    # Calculate fatal share
    result['fatal_share'] = result['fatal_accidents'] / result['total_accidents']

    # Keep only required columns
    result = result[['region', 'fatal_share']]

    return result
