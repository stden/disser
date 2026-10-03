import pandas as pd


def solve(accidents, population):
    """
    Рассчитывает долю каждой категории ДТП в общем числе ДТП региона за 2023 год.

    Args:
        accidents: DataFrame с колонками: region, year, month, category, severity, accidents, dead, injured
        population: DataFrame с колонками: region, year, population (не используется)

    Returns:
        DataFrame с колонками: region, category, share_pct
    """

    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Если данных за 2023 год нет, возвращаем пустой DataFrame с нужной схемой
    if df_2023.empty:
        return pd.DataFrame(columns=['region', 'category', 'share_pct'])

    # Группируем по (region, category) и суммируем количество ДТП
    grouped = df_2023.groupby(['region', 'category'])['accidents'].sum().reset_index()
    grouped.columns = ['region', 'category', 'accidents_count']

    # Рассчитываем общее число ДТП в каждом регионе за 2023 год
    region_totals = grouped.groupby('region')['accidents_count'].sum().reset_index()
    region_totals.columns = ['region', 'total_accidents']

    # Объединяем для расчета доли
    result = grouped.merge(region_totals, on='region')

    # Рассчитываем долю в процентах
    result['share_pct'] = (result['accidents_count'] / result['total_accidents'] * 100).round(1)

    # Выбираем только нужные колонки
    result = result[['region', 'category', 'share_pct']]

    # Сортируем по (region, category) для воспроизводимости
    result = result.sort_values(['region', 'category']).reset_index(drop=True)

    return result
