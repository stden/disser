import pandas as pd


def solve(accidents, population):
    """
    Calculate accidents and deaths by region for 2023.

    Args:
        accidents: DataFrame with accident data
        population: DataFrame with population data (unused for this task)

    Returns:
        DataFrame with columns: region, accidents, dead
        Sorted by accidents (descending), then by region name
    """
    df_2023 = accidents[accidents['year'] == 2023]

    result = df_2023.groupby('region').agg({
        'accidents': 'sum',
        'dead': 'sum'
    }).reset_index()

    result = result.sort_values(
        by=['accidents', 'region'],
        ascending=[False, True]
    )

    return result.reset_index(drop=True)
