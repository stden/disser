import pandas as pd

def solve(accidents, population):
    """
    Calculate accident severity for summer and winter 2023 by region.

    Severity is calculated as average consequences (dead + injured) per accident.
    """

    # Filter for 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Define seasons
    summer_months = [6, 7, 8]
    winter_months = [12, 1, 2]

    results = []

    # Get unique regions from 2023 data
    regions = accidents_2023['region'].unique()

    for region in regions:
        # Filter by region
        region_data = accidents_2023[accidents_2023['region'] == region]

        # Calculate summer metrics
        summer_data = region_data[region_data['month'].isin(summer_months)]
        if not summer_data.empty:
            total_accidents_summer = summer_data['accidents'].sum()
            total_consequences_summer = summer_data['dead'].sum() + summer_data['injured'].sum()

            if total_accidents_summer > 0:
                severity_summer = total_consequences_summer / total_accidents_summer
            else:
                severity_summer = 0
        else:
            severity_summer = 0

        # Calculate winter metrics
        winter_data = region_data[region_data['month'].isin(winter_months)]
        if not winter_data.empty:
            total_accidents_winter = winter_data['accidents'].sum()
            total_consequences_winter = winter_data['dead'].sum() + winter_data['injured'].sum()

            if total_accidents_winter > 0:
                severity_winter = total_consequences_winter / total_accidents_winter
            else:
                severity_winter = 0
        else:
            severity_winter = 0

        results.append({
            'region': region,
            'severity_summer': severity_summer,
            'severity_winter': severity_winter
        })

    result_df = pd.DataFrame(results)
    return result_df
