import pandas as pd


def solve(accidents, population):
    # Агрегируем количество ДТП по регионам и годам
    accidents_by_region_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Разделяем данные по годам
    accidents_2022 = accidents_by_region_year[accidents_by_region_year['year'] == 2022][['region', 'accidents']]
    accidents_2022.columns = ['region', 'accidents_2022']

    accidents_2023 = accidents_by_region_year[accidents_by_region_year['year'] == 2023][['region', 'accidents']]
    accidents_2023.columns = ['region', 'accidents_2023']

    # Объединяем данные за оба года (inner join - только регионы с данными за оба года)
    merged = pd.merge(accidents_2022, accidents_2023, on='region', how='inner')

    # Рассчитываем процентное изменение
    merged['change_pct'] = ((merged['accidents_2023'] - merged['accidents_2022']) / merged['accidents_2022'] * 100).round(1)

    # Возвращаем результат с требуемыми столбцами
    return merged[['region', 'change_pct']]
