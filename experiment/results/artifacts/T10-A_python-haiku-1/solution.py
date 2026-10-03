import pandas as pd


def solve(accidents, population):
    """
    Вычисляет число погибших в ДТП по стране нарастающим итогом по месяцам 2023 года.

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении

    Returns:
        DataFrame с колонками: month, dead_cumulative
    """
    # Фильтруем данные по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Группируем по месяцам и суммируем погибших
    dead_by_month = accidents_2023.groupby('month')['dead'].sum().reset_index()
    dead_by_month.columns = ['month', 'dead']

    # Сортируем по месяцам для корректного вычисления нарастающего итога
    dead_by_month = dead_by_month.sort_values('month').reset_index(drop=True)

    # Вычисляем нарастающий итог (cumulative sum)
    dead_by_month['dead_cumulative'] = dead_by_month['dead'].cumsum()

    # Оставляем только требуемые колонки
    result = dead_by_month[['month', 'dead_cumulative']]

    return result
