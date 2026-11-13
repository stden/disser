import pandas as pd


def solve(accidents, population):
    """
    Считает количество месяцев 2023 года в каждом регионе,
    когда в ДТП погибли люди (dead > 0).
    Включает регионы с ДТП, но без погибших (с нулём).
    """
    # Фильтруем по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Получаем все регионы, которые имели ДТП в 2023
    regions_2023 = accidents_2023['region'].unique()

    # Фильтруем по наличию погибших (dead > 0)
    accidents_with_deaths = accidents_2023[accidents_2023['dead'] > 0]

    # Группируем по регионам и считаем уникальные месяцы с погибшими
    months_with_deaths = accidents_with_deaths.groupby('region')['month'].nunique().reset_index()
    months_with_deaths.columns = ['region', 'months_with_deaths']

    # Добавляем регионы, у которых были ДТП, но не было погибших
    result = pd.DataFrame({'region': regions_2023, 'months_with_deaths': 0})

    # Обновляем значения для регионов, где были погибшие
    for idx, row in months_with_deaths.iterrows():
        result.loc[result['region'] == row['region'], 'months_with_deaths'] = row['months_with_deaths']

    # Сортируем по названию региона для стабильности
    result = result.sort_values('region').reset_index(drop=True)

    return result
