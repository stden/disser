import pandas as pd


def solve(accidents, population):
    """
    Расчет тяжести последствий ДТП по регионам.
    severity_index = погибшие / (погибшие + раненые) × 100
    """
    # Группируем по регионам и суммируем погибших и раненых
    by_region = accidents.groupby('region')[['dead', 'injured']].sum()

    # Считаем всего пострадавших (погибшие + раненые)
    by_region['total_casualties'] = by_region['dead'] + by_region['injured']

    # Исключаем регионы без пострадавших
    by_region = by_region[by_region['total_casualties'] > 0]

    # Рассчитываем индекс тяжести и округляем до одного знака
    by_region['severity_index'] = (by_region['dead'] / by_region['total_casualties'] * 100).round(1)

    # Возвращаем результат с требуемыми колонками
    result = by_region[['severity_index']].reset_index()

    return result


if __name__ == '__main__':
    # Загружаем данные
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    # Вызываем функцию
    result = solve(accidents, population)

    print(result)
