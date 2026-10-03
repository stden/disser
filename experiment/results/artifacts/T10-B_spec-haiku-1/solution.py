import pandas as pd


def solve(accidents, population):
    """
    Calculate cumulative deaths from traffic accidents by month for 2023.

    Parameters:
    -----------
    accidents : pandas.DataFrame
        Traffic accidents data with columns: region, year, month, category,
        severity, accidents, dead, injured
    population : pandas.DataFrame
        Population data (not used in this calculation)

    Returns:
    --------
    pandas.DataFrame
        Table with columns 'month' and 'dead_cumulative', sorted by month
    """
    # Filter data for year 2023
    data_2023 = accidents[accidents['year'] == 2023].copy()

    # If no data for 2023, return empty DataFrame with correct structure
    if data_2023.empty:
        return pd.DataFrame({'month': pd.Series(dtype='int64'),
                            'dead_cumulative': pd.Series(dtype='int64')})

    # Group by month and sum dead (treats NaN as 0 by default)
    monthly_dead = data_2023.groupby('month')['dead'].sum().reset_index()
    monthly_dead.columns = ['month', 'dead_total']

    # Calculate cumulative sum
    monthly_dead['dead_cumulative'] = monthly_dead['dead_total'].cumsum()

    # Keep only month and dead_cumulative columns
    result = monthly_dead[['month', 'dead_cumulative']].copy()

    # Ensure correct data types
    result['month'] = result['month'].astype('int64')
    result['dead_cumulative'] = result['dead_cumulative'].astype('int64')

    # Sort by month (should already be sorted, but ensure it)
    result = result.sort_values('month').reset_index(drop=True)

    return result
