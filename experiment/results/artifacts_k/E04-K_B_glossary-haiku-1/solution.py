import pandas as pd

def solve(accidents, population):
    """
    Рассчитайте тяжесть последствий летом и зимой 2023 года по регионам.

    Args:
        accidents: DataFrame с колонками region, year, month, category, severity,
                   accidents, dead, injured
        population: DataFrame с колонками region, year, population

    Returns:
        DataFrame с колонками region, severity_summer, severity_winter
    """

    # Фильтруем данные только за 2023 год
    df = accidents[accidents['year'] == 2023].copy()

    # Определяем летний период (месяцы 6, 7, 8) и зимний (месяцы 1, 2, 12)
    summer_months = [6, 7, 8]
    winter_months = [1, 2, 12]

    # Летние данные
    summer_data = df[df['month'].isin(summer_months)].groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Зимние данные
    winter_data = df[df['month'].isin(winter_months)].groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Функция для расчета тяжести последствий
    def calculate_severity(dead, injured):
        total_victims = dead + injured
        if total_victims == 0:
            return 0.0
        return round((dead / total_victims) * 100, 1)

    # Рассчитываем severity для летнего периода
    summer_data['severity_summer'] = summer_data.apply(
        lambda row: calculate_severity(row['dead'], row['injured']),
        axis=1
    )

    # Рассчитываем severity для зимнего периода
    winter_data['severity_winter'] = winter_data.apply(
        lambda row: calculate_severity(row['dead'], row['injured']),
        axis=1
    )

    # Объединяем результаты
    result = summer_data[['region', 'severity_summer']].merge(
        winter_data[['region', 'severity_winter']],
        on='region',
        how='outer'
    )

    # Сортируем по регионам для удобства
    result = result.sort_values('region').reset_index(drop=True)

    return result
