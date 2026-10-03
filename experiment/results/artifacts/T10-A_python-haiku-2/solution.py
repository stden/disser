import pandas as pd


def solve(accidents, population):
    # Фильтруем данные по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Группируем по месяцам и суммируем погибших
    dead_by_month = accidents_2023.groupby('month')['dead'].sum().reset_index()
    dead_by_month = dead_by_month.sort_values('month')

    # Вычисляем нарастающий итог
    dead_by_month['dead_cumulative'] = dead_by_month['dead'].cumsum()

    # Возвращаем только требуемые столбцы
    result = dead_by_month[['month', 'dead_cumulative']].copy()

    return result
