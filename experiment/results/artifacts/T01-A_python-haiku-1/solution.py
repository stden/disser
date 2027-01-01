import pandas as pd


def solve(accidents, population):
    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023]

    # Группируем по регионам и суммируем accidents и dead
    result = df_2023.groupby('region')[['accidents', 'dead']].sum().reset_index()

    # Сортируем по accidents (убывание), затем по region (возрастание)
    result = result.sort_values(
        by=['accidents', 'region'],
        ascending=[False, True]
    )

    # Переименовываем столбцы если нужно (уже есть нужные имена)
    # Убеждаемся, что столбцы в правильном порядке
    result = result[['region', 'accidents', 'dead']]

    # Сбрасываем индекс
    result = result.reset_index(drop=True)

    return result
