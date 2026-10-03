import pandas as pd


def solve(accidents, population):
    """
    Найти регионы, где социальный риск в 2023 году был выше, чем в среднем по стране.

    Социальный риск = число ДТП на 100 тыс. населения
    """
    # Фильтруем данные по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Агрегируем ДТП по регионам (суммируем все ДТП в 2023 году)
    accidents_by_region = accidents_2023.groupby('region')['accidents'].sum().reset_index()

    # Объединяем с данными о населении
    data = accidents_by_region.merge(population_2023, on='region', how='inner')

    # Рассчитываем социальный риск (коэффициент на 100 тыс. населения)
    data['social_risk'] = (data['accidents'] / data['population']) * 100000

    # Рассчитываем средний риск по стране
    average_risk = data['social_risk'].mean()

    # Фильтруем регионы с риском выше среднего
    result = data[data['social_risk'] > average_risk][['region', 'social_risk']].copy()

    # Сортируем по убыванию риска
    result = result.sort_values('social_risk', ascending=False).reset_index(drop=True)

    return result
