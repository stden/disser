import pandas as pd


def solve(accidents, population):
    """
    Calculate severity of consequences in summer and winter 2023 by region.

    Severity = (dead + injured) / population * 100000
    Summer 2023: months 6, 7, 8
    Winter 2023: months 12 (2022), 1, 2 (2023)
    """

    # Filter for 2023 and 2022 data
    df_2023 = accidents[accidents['year'] == 2023].copy()
    df_2022 = accidents[accidents['year'] == 2022].copy()

    # Combine data for winter (dec 2022, jan-feb 2023) and summer (jun-aug 2023)
    winter_data = pd.concat([
        df_2022[df_2022['month'] == 12],  # December 2022
        df_2023[(df_2023['month'] == 1) | (df_2023['month'] == 2)]  # January, February 2023
    ])

    summer_data = df_2023[(df_2023['month'] >= 6) & (df_2023['month'] <= 8)]  # June, July, August 2023

    # Group by region and sum dead + injured
    winter_agg = winter_data.groupby('region')[['dead', 'injured']].sum()
    winter_agg['total_casualties'] = winter_agg['dead'] + winter_agg['injured']

    summer_agg = summer_data.groupby('region')[['dead', 'injured']].sum()
    summer_agg['total_casualties'] = summer_agg['dead'] + summer_agg['injured']

    # Get population for 2023
    pop_2023 = population[population['year'] == 2023][['region', 'population']].set_index('region')

    # Merge with population and calculate severity
    winter_severity = winter_agg.join(pop_2023)
    winter_severity['severity_winter'] = (winter_severity['total_casualties'] / winter_severity['population'] * 100000).round(4)

    summer_severity = summer_agg.join(pop_2023)
    summer_severity['severity_summer'] = (summer_severity['total_casualties'] / summer_severity['population'] * 100000).round(4)

    # Prepare result
    result = pd.DataFrame()
    result['region'] = winter_severity.index
    result['severity_winter'] = winter_severity['severity_winter'].values

    summer_by_region = summer_severity[['severity_summer']].reset_index()
    result = result.merge(summer_by_region, on='region', how='outer')

    # Sort by region for consistency
    result = result.sort_values('region').reset_index(drop=True)

    return result[['region', 'severity_summer', 'severity_winter']]
