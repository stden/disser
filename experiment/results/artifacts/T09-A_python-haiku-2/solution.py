import pandas as pd


def solve(accidents, population):
    # Группируем по году и региону, суммируем количество ДТП
    accidents_by_year_region = accidents.groupby(['year', 'region'])['accidents'].sum().reset_index()

    # Ранжируем внутри каждого года
    # Сортируем по году, затем по убыванию количества ДТП, затем по возрастанию названия региона
    accidents_by_year_region = accidents_by_year_region.sort_values(
        by=['year', 'accidents', 'region'],
        ascending=[True, False, True]
    )

    # Добавляем ранги (resetting на каждый год)
    accidents_by_year_region['rank'] = accidents_by_year_region.groupby('year').cumcount() + 1

    # Берем только тройку лидеров (rank 1, 2, 3)
    result = accidents_by_year_region[accidents_by_year_region['rank'] <= 3]

    # Выбираем нужные столбцы и сортируем результат по году и рангу
    result = result[['year', 'region', 'rank']].sort_values(by=['year', 'rank'])

    return result
