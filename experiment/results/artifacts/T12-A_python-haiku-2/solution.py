import pandas as pd


def solve(accidents, population):
    """
    Calculate average number of injured per accident by category for 2022-2023,
    filtered to categories with at least 100 accidents over the period.

    Returns:
        DataFrame with columns: category, injured_per_accident
    """
    # Filter for years 2022-2023
    filtered = accidents[accidents['year'].isin([2022, 2023])]

    # Group by category and sum accidents and injured
    grouped = filtered.groupby('category').agg({
        'accidents': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Filter to categories with at least 100 accidents
    grouped = grouped[grouped['accidents'] >= 100]

    # Calculate injured per accident
    grouped['injured_per_accident'] = (grouped['injured'] / grouped['accidents']).round(2)

    # Select and rename columns
    result = grouped[['category', 'injured_per_accident']].copy()

    # Sort by injured_per_accident (descending), then by category (ascending)
    result = result.sort_values(
        by=['injured_per_accident', 'category'],
        ascending=[False, True]
    )

    return result.reset_index(drop=True)
