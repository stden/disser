import pandas as pd


def solve(accidents, population):
    """
    Calculate seasonal index of accidents by month.

    For each month:
    1. Sum accidents across all regions for each year
    2. Average the sums across all years
    3. Compute seasonal_index = month_average / grand_average
    4. Round to 3 decimal places
    """

    # Group by month and year, summing accidents across all regions
    monthly_yearly = accidents.groupby(['month', 'year'])['accidents'].sum().reset_index()

    # For each month, compute average across years
    monthly_avg = monthly_yearly.groupby('month')['accidents'].mean()

    # Compute grand average (average of the 12 monthly averages)
    grand_avg = monthly_avg.mean()

    # If grand_avg is 0, we'll get inf/nan which is acceptable for edge case
    seasonal_indices = monthly_avg / grand_avg

    # Round to 3 decimal places
    seasonal_indices = seasonal_indices.round(3)

    # Create result dataframe with all months 1-12
    result = pd.DataFrame({
        'month': range(1, 13),
        'seasonal_index': [seasonal_indices.get(m, float('nan')) for m in range(1, 13)]
    })

    return result
