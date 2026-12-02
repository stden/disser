import pandas as pd


def solve(accidents, population):
    """
    Найти регионы, где социальный риск в 2023 году выше среднего по стране.

    Социальный риск = число погибших на 100 тыс. населения, округление до 2 знаков.
    Средний по стране рассчитывается по суммарным величинам:
    (сумма погибших всех регионов) / (сумма населения всех регионов) × 100,000
    """
    # Фильтруем данные ДТП за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Агрегируем по регионам: суммируем погибших
    accidents_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_dead']

    # Фильтруем население за 2023 год
    population_2023 = population[population['year'] == 2023][['region', 'population']]

    # Соединяем данные ДТП с населением
    merged = accidents_by_region.merge(population_2023, on='region', how='inner')

    # Рассчитываем социальный риск для каждого региона
    merged['social_risk'] = (merged['total_dead'] / merged['population'] * 100000).round(2)

    # Рассчитываем средний риск по стране
    total_dead_country = merged['total_dead'].sum()
    total_population_country = merged['population'].sum()
    country_average_risk = (total_dead_country / total_population_country * 100000)

    # Фильтруем регионы, где риск выше среднего
    result = merged[merged['social_risk'] > country_average_risk][['region', 'social_risk']]

    # Сортируем по региону (алфавитически)
    result = result.sort_values('region').reset_index(drop=True)

    return result
