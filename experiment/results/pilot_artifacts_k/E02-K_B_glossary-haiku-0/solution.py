import pandas as pd


def solve(accidents, population):
    """
    Рассчитать тяжесть последствий ДТП по регионам за 2023 год.

    Тяжесть последствий = погибшие / (погибшие + раненые) × 100
    Если пострадавших нет, severity = 0
    Округление до 1 знака
    """
    # Отфильтровать данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Сгруппировать по регионам и просуммировать dead и injured
    severity_data = accidents_2023.groupby('region')[['dead', 'injured']].sum().reset_index()

    # Рассчитать severity
    severity_data['total_victims'] = severity_data['dead'] + severity_data['injured']
    severity_data['severity'] = severity_data.apply(
        lambda row: round(row['dead'] / row['total_victims'] * 100, 1)
        if row['total_victims'] > 0 else 0,
        axis=1
    )

    # Вернуть результат с необходимыми столбцами
    result = severity_data[['region', 'severity']]
    return result
