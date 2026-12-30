import pandas as pd


def solve(accidents, population):
    # Фильтруем летний период (месяцы 6, 7, 8)
    summer = accidents[accidents['month'].isin([6, 7, 8])]

    # Группируем по category и severity, суммируем метрики
    grouped = summer.groupby(['category', 'severity']).agg({
        'accidents': 'sum',
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Рассчитываем severity как среднее количество пострадавших (погибших + раненых) на одно ДТП
    grouped['severity'] = (grouped['dead'] + grouped['injured']) / grouped['accidents']

    # Возвращаем только нужные столбцы
    result = grouped[['category', 'severity']]

    return result
