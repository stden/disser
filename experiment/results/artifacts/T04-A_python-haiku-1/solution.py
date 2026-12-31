import pandas as pd


def solve(accidents, population):
    # Агрегируем ДТП по регионам и годам
    accidents_by_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Создаем таблицы для 2022 и 2023
    accidents_2022 = accidents_by_year[accidents_by_year['year'] == 2022][['region', 'accidents']].rename(columns={'accidents': 'accidents_2022'})
    accidents_2023 = accidents_by_year[accidents_by_year['year'] == 2023][['region', 'accidents']].rename(columns={'accidents': 'accidents_2023'})

    # Объединяем таблицы (inner join - остаются только регионы с данными за оба года)
    merged = accidents_2022.merge(accidents_2023, on='region', how='inner')

    # Вычисляем процентное изменение
    merged['change_pct'] = ((merged['accidents_2023'] - merged['accidents_2022']) / merged['accidents_2022'] * 100).round(1)

    # Возвращаем результат с требуемыми столбцами
    result = merged[['region', 'change_pct']]

    return result
