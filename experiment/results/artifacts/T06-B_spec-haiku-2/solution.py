import pandas as pd

def solve(accidents, population):
    """
    Рассчитать сезонный индекс аварийности по стране.

    Входы:
      - accidents: DataFrame с колонками [region, year, month, category, severity, accidents, dead, injured]
      - population: DataFrame (не используется)

    Выходы:
      - DataFrame с колонками [month, seasonal_index]
    """

    # Обработка пустого датасета
    if accidents.empty:
        return pd.DataFrame(columns=['month', 'seasonal_index'])

    # Шаг 1: Просуммировать accidents для каждого (year, month) по всем регионам и категориям
    monthly_totals = accidents.groupby(['year', 'month'])['accidents'].sum().reset_index()

    # Шаг 2: Для каждого месяца усредни по годам
    monthly_avg = monthly_totals.groupby('month')['accidents'].mean().reset_index()
    monthly_avg.columns = ['month', 'avg_accidents']

    # Шаг 3: Вычисли среднее из всех средних значений месяцев
    overall_avg = monthly_avg['avg_accidents'].mean()

    # Шаг 4: Вычисли сезонный индекс для каждого месяца
    monthly_avg['seasonal_index'] = (monthly_avg['avg_accidents'] / overall_avg).round(3)

    # Шаг 5: Вернули результат с нужными колонками, отсортированный по месяцам
    result = monthly_avg[['month', 'seasonal_index']].sort_values('month').reset_index(drop=True)

    return result
