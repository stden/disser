import pandas as pd


def solve(accidents, population):
    """
    Рассчитать долю каждой категории ДТП в общем числе ДТП региона за 2023 год.

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении (не используется)

    Returns:
        DataFrame с колонками: region, category, share_pct
    """
    # Фильтруем данные по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Группируем по регионам и категориям, суммируем число ДТП
    by_region_category = (
        accidents_2023
        .groupby(['region', 'category'])['accidents']
        .sum()
        .reset_index()
    )

    # Рассчитываем общее число ДТП по регионам
    by_region_total = (
        accidents_2023
        .groupby('region')['accidents']
        .sum()
        .reset_index()
        .rename(columns={'accidents': 'total_accidents'})
    )

    # Объединяем для расчета доли
    result = by_region_category.merge(by_region_total, on='region')

    # Рассчитываем долю в процентах и округляем до одного знака
    result['share_pct'] = (result['accidents'] / result['total_accidents'] * 100).round(1)

    # Возвращаем требуемые колонки
    return result[['region', 'category', 'share_pct']]
