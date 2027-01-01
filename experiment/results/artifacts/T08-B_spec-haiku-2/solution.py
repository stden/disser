import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Определяет для каждого региона количество месяцев 2023 года,
    в которых произошло хотя бы одно ДТП со смертельным исходом.

    Args:
        accidents: DataFrame с ДТП
        population: DataFrame с населением (не используется)

    Returns:
        DataFrame с колонками [region, months_with_deaths]
    """
    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Если нет данных за 2023, возвращаем пустой результат
    if df_2023.empty:
        return pd.DataFrame(columns=['region', 'months_with_deaths'])

    # Обрабатываем NaN значения в dead как 0
    df_2023['dead'] = df_2023['dead'].fillna(0)

    # Группируем по (region, month) и суммируем dead
    monthly_deaths = df_2023.groupby(['region', 'month'])['dead'].sum().reset_index()

    # Фильтруем только месяцы с погибшими (dead > 0)
    months_with_deaths = monthly_deaths[monthly_deaths['dead'] > 0]

    # Подсчитываем количество уникальных месяцев с погибшими для каждого региона
    result = months_with_deaths.groupby('region')['month'].nunique().reset_index()
    result.columns = ['region', 'months_with_deaths']

    # Добавляем регионы, где были ДТП, но нет погибших (months_with_deaths = 0)
    regions_with_accidents = df_2023['region'].unique()
    regions_in_result = result['region'].unique()

    regions_without_deaths = set(regions_with_accidents) - set(regions_in_result)

    if regions_without_deaths:
        additional_rows = pd.DataFrame({
            'region': list(regions_without_deaths),
            'months_with_deaths': 0
        })
        result = pd.concat([result, additional_rows], ignore_index=True)

    # Сортируем по region
    result = result.sort_values('region').reset_index(drop=True)

    # Обеспечиваем правильные типы данных
    result['months_with_deaths'] = result['months_with_deaths'].astype('int64')

    return result
