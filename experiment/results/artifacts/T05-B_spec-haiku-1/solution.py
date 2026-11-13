import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет долю каждой категории ДТП в общем числе ДТП региона за 2023 год.

    Args:
        accidents: DataFrame с ДТП
        population: DataFrame с населением (не используется)

    Returns:
        DataFrame с колонками: region, category, share_pct
    """
    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023].copy()

    if df_2023.empty:
        return pd.DataFrame(columns=['region', 'category', 'share_pct'])

    # Заменяем NaN в колонке 'accidents' на 0
    df_2023['accidents'] = df_2023['accidents'].fillna(0)

    # Группируем по (region, category) и суммируем количество ДТП
    category_totals = df_2023.groupby(['region', 'category'], as_index=False)['accidents'].sum()

    # Группируем по region и суммируем всего ДТП
    region_totals = df_2023.groupby('region', as_index=False)['accidents'].sum()
    region_totals.rename(columns={'accidents': 'total_accidents'}, inplace=True)

    # Мержим для получения доли
    result = category_totals.merge(region_totals, on='region', how='left')

    # Вычисляем долю в процентах
    result['share_pct'] = (result['accidents'] / result['total_accidents'] * 100).round(1)

    # Оставляем только нужные колонки
    result = result[['region', 'category', 'share_pct']]

    # Сортируем по порядку первого появления в исходных данных 2023
    region_order = df_2023['region'].unique()
    category_order = {cat: idx for idx, cat in enumerate(df_2023['category'].unique())}

    result['region_order'] = result['region'].map({r: idx for idx, r in enumerate(region_order)})
    result['category_order'] = result['category'].map(category_order)

    result = result.sort_values(['region_order', 'category_order']).drop(
        columns=['region_order', 'category_order']
    ).reset_index(drop=True)

    return result
