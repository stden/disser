import pandas as pd

def solve(accidents, population):
    # Фильтруем данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Суммируем погибших по регионам за 2023
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    # Берем население по регионам за 2023
    pop_by_region = population_2023[['region', 'population']].copy()

    # Объединяем данные
    merged = dead_by_region.merge(pop_by_region, on='region', how='inner')

    # Вычисляем социальный риск для каждого региона
    merged['social_risk'] = (merged['dead'] / merged['population'] * 100000).round(2)

    # Вычисляем национальный социальный риск
    total_dead = merged['dead'].sum()
    total_population = merged['population'].sum()
    national_risk = total_dead / total_population * 100000

    # Отбираем регионы с риском выше национального среднего
    result = merged[merged['social_risk'] > national_risk][['region', 'social_risk']]

    # Сортируем по убыванию риска, потом по алфавиту (согласно глоссарию)
    result = result.sort_values(['social_risk', 'region'], ascending=[False, True])

    return result.reset_index(drop=True)
