import pandas as pd

def solve(accidents, population):
    """
    Calculate the share of fatal accidents by region for 2022-2023.

    Returns DataFrame with columns: region, fatal_share
    """
    # Filter data for 2022-2023
    filtered_accidents = accidents[accidents['year'].isin([2022, 2023])]

    result = []

    for region in filtered_accidents['region'].unique():
        region_data = filtered_accidents[filtered_accidents['region'] == region]

        # Total number of accidents in the region
        total_accidents = region_data['accidents'].sum()

        # Number of fatal accidents
        fatal_accidents = region_data[region_data['severity'] == 'со смертельным исходом']['accidents'].sum()

        # Calculate share
        if total_accidents > 0:
            fatal_share = fatal_accidents / total_accidents
        else:
            fatal_share = 0.0

        result.append({
            'region': region,
            'fatal_share': fatal_share
        })

    return pd.DataFrame(result)
