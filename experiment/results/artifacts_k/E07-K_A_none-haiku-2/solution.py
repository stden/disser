import pandas as pd


def solve(accidents, population):
    """
    Calculate severity of accident consequences by category in summer period.

    Args:
        accidents: DataFrame with accident data
        population: DataFrame with population data (not used in this calculation)

    Returns:
        DataFrame with columns: category, severity
    """
    # Filter summer period (months 6, 7, 8)
    summer = accidents[accidents['month'].isin([6, 7, 8])]

    # Group by category and sum consequences (dead + injured)
    result = summer.groupby('category').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Calculate severity as total harm (dead + injured)
    result['severity'] = result['dead'] + result['injured']

    # Return only required columns
    return result[['category', 'severity']]
