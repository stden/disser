import pandas as pd


def solve(accidents, population):
    # Суммируем ДТП по всем регионам для каждой комбинации год-месяц
    monthly_by_year = accidents.groupby(['year', 'month'])['accidents'].sum().reset_index()

    # Для каждого месяца вычисляем среднее по всем годам
    monthly_avg = monthly_by_year.groupby('month')['accidents'].mean().reset_index()
    monthly_avg.columns = ['month', 'monthly_mean']

    # Вычисляем среднее всех 12 месячных средних
    overall_mean = monthly_avg['monthly_mean'].mean()

    # Вычисляем сезонный индекс: среднее месяца / среднее всех месяцев
    monthly_avg['seasonal_index'] = (monthly_avg['monthly_mean'] / overall_mean).round(3)

    # Возвращаем только нужные столбцы
    return monthly_avg[['month', 'seasonal_index']]
