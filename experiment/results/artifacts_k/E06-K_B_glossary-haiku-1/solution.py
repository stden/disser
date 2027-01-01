import pandas as pd

def solve(accidents, population):
    """
    Рассчитывает долю смертельных ДТП по регионам за 2022-2023 годы.

    Args:
        accidents: DataFrame с ДТП
        population: DataFrame с население

    Returns:
        DataFrame с колонками region и fatal_share
    """
    # Фильтруем данные за 2022-2023 годы
    filtered_accidents = accidents[accidents['year'].isin([2022, 2023])].copy()

    # Определяем смертельные ДТП
    fatal_accidents = filtered_accidents[filtered_accidents['severity'] == 'со смертельным исходом']

    # Подсчитываем число смертельных ДТП и всех ДТП по регионам
    fatal_count = fatal_accidents.groupby('region')['accidents'].sum()
    total_count = filtered_accidents.groupby('region')['accidents'].sum()

    # Вычисляем долю
    fatal_share = (fatal_count / total_count * 100).round(2)

    # Формируем результат
    result = pd.DataFrame({
        'region': fatal_share.index,
        'fatal_share': fatal_share.values
    })

    return result.reset_index(drop=True)
