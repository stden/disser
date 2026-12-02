import pandas as pd

def solve(accidents, population):
    """
    Calculate severity of consequences of traffic accidents by region for 2023.

    Severity = number of deaths per 100 injured:
    dead / (dead + injured) * 100, rounded to 1 decimal place.
    If no injured, severity = 0.
    """

    # Filter for 2023 only
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Group by region and sum dead and injured
    grouped = df_2023.groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Calculate severity
    grouped['total_injured'] = grouped['dead'] + grouped['injured']
    grouped['severity'] = grouped.apply(
        lambda row: 0 if row['total_injured'] == 0
        else round(row['dead'] / row['total_injured'] * 100, 1),
        axis=1
    )

    # Return only required columns
    result = grouped[['region', 'severity']]

    return result
