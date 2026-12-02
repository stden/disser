import pandas as pd


def solve(accidents, population):
    """
    Calculates seasonal index of accidents by month.

    For each month:
    1. Sum accidents across all regions for each year
    2. Average across years
    3. Calculate seasonal index = monthly_average / overall_average
    """
    # Group by year and month, sum accidents across all regions
    monthly_accidents = accidents.groupby(['year', 'month'])['accidents'].sum().reset_index()

    # For each month, calculate average across years
    monthly_avg = monthly_accidents.groupby('month')['accidents'].mean()

    # Calculate overall average (mean of all 12 monthly averages)
    overall_avg = monthly_avg.mean()

    # Calculate seasonal index for each month
    seasonal_index = monthly_avg / overall_avg

    # Round to 3 decimal places
    seasonal_index = seasonal_index.round(3)

    # Create result dataframe
    result = pd.DataFrame({
        'month': seasonal_index.index,
        'seasonal_index': seasonal_index.values
    })

    return result
