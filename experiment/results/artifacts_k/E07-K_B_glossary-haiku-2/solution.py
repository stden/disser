import pandas as pd


def solve(accidents, population):
    """
    Рассчитать тяжесть последствий по категориям ДТП в летний период.

    Летний период: июнь (6), июль (7), август (8)
    Тяжесть = (погибшие / (погибшие + раненые)) * 100, округление до 1 знака
    """
    # Фильтруем летний период (месяцы 6, 7, 8)
    summer_accidents = accidents[accidents['month'].isin([6, 7, 8])].copy()

    # Группируем по категориям и суммируем погибших и раненых
    grouped = summer_accidents.groupby('category')[['dead', 'injured']].sum()

    # Рассчитываем тяжесть последствий
    grouped['severity'] = (grouped['dead'] / (grouped['dead'] + grouped['injured'])) * 100

    # Округляем до 1 знака
    grouped['severity'] = grouped['severity'].round(1)

    # Выбираем только требуемые столбцы и сбрасываем индекс
    result = grouped[['severity']].reset_index()

    return result
