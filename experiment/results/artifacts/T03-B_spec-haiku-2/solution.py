import pandas as pd


def solve(accidents, population):
    """
    Рассчитать индекс тяжести ДТП по регионам.

    Args:
        accidents: DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
        population: DataFrame с колонками region, year, population (не используется в этой задаче)

    Returns:
        DataFrame с колонками region, severity_index
    """
    agg = accidents.groupby('region')[['dead', 'injured']].sum()

    agg['total'] = agg['dead'] + agg['injured']

    agg = agg[agg['total'] > 0]

    agg['severity_index'] = (agg['dead'] / agg['total'] * 100).round(1)

    result = agg[['severity_index']].reset_index()
    result = result.sort_values('region').reset_index(drop=True)

    return result
