import pandas as pd


def solve(accidents, population):
    """
    Подсчитывает для каждого региона количество месяцев в 2023 году,
    когда в ДТП погиб хотя бы один человек.

    Args:
        accidents (pd.DataFrame): таблица ДТП
        population (pd.DataFrame): таблица населения (не используется)

    Returns:
        pd.DataFrame: с колонками (region, months_with_deaths), отсортировано по region
    """
    # Отфильтровать по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Найти месяцы с погибшими: для каждого (region, month) проверить, есть ли dead > 0
    months_with_deaths = accidents_2023[accidents_2023['dead'] > 0].copy()

    # Получить уникальные пары (region, month) с погибшими
    months_with_deaths_unique = months_with_deaths[['region', 'month']].drop_duplicates()

    # Подсчитать количество уникальных месяцев с погибшими для каждого региона
    deaths_count = months_with_deaths_unique.groupby('region')['month'].count().reset_index()
    deaths_count.columns = ['region', 'months_with_deaths']

    # Получить все регионы в данных за 2023 год
    all_regions = accidents_2023[['region']].drop_duplicates().reset_index(drop=True)

    # Объединить с подсчётом, заполнив нулями для регионов без погибших
    result = all_regions.merge(deaths_count, on='region', how='left')
    result['months_with_deaths'] = result['months_with_deaths'].fillna(0).astype(int)

    # Отсортировать по region
    result = result.sort_values('region').reset_index(drop=True)

    return result
