import pandas as pd

def solve(accidents, population):
    """
    Вычислить число погибших в ДТП по стране нарастающим итогом по месяцам 2023 года.

    Args:
        accidents: DataFrame с ДТП (region, year, month, category, severity, accidents, dead, injured)
        population: DataFrame с населением (region, year, population)

    Returns:
        DataFrame с колонками [month, dead_cumulative]
    """
    # Фильтруем по году 2023
    df_2023 = accidents[accidents['year'] == 2023]

    # Группируем по месяцам и суммируем мёртвых
    monthly_dead = df_2023.groupby('month')['dead'].sum().reset_index()

    # Создаём полный диапазон месяцев 1-12
    all_months = pd.DataFrame({'month': range(1, 13)})

    # Присоединяем данные о мёртвых, заполняя пропуски нулями
    result = all_months.merge(
        monthly_dead,
        on='month',
        how='left'
    ).fillna(0)

    # Вычисляем нарастающий итог (cumulative sum)
    result['dead_cumulative'] = result['dead'].cumsum().astype('int64')

    # Оставляем только необходимые столбцы
    result = result[['month', 'dead_cumulative']].copy()
    result = result.astype({'month': 'int64', 'dead_cumulative': 'int64'})

    return result
