import pandas as pd


def solve(accidents, population):
    """
    Calculate severity of consequences by accident categories during summer period.

    Summer period: months 6 (June), 7 (July), 8 (August)
    Severity = (dead / (dead + injured)) * 100, rounded to 1 decimal place
    If no victims, severity = 0
    """
    # Filter for summer months (6, 7, 8)
    summer_accidents = accidents[accidents['month'].isin([6, 7, 8])]

    # Group by category and sum dead and injured
    grouped = summer_accidents.groupby('category').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Calculate severity
    def calculate_severity(row):
        total_victims = row['dead'] + row['injured']
        if total_victims == 0:
            return 0.0
        return round(row['dead'] / total_victims * 100, 1)

    grouped['severity'] = grouped.apply(calculate_severity, axis=1)

    # Return only required columns
    result = grouped[['category', 'severity']]

    return result
