import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает индекс тяжести ДТП (погибшие / (погибшие + раненые) × 100) для каждого региона.

    Args:
        accidents: DataFrame с данными ДТП
        population: DataFrame с данными о населении (не используется)

    Returns:
        DataFrame с колонками [region, severity_index]
    """
    # Агрегировать данные по регионам: суммировать dead и injured
    agg_data = accidents.groupby('region', sort=False).agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Вычислить тяжесть: погибшие / (погибшие + раненые) × 100
    agg_data['total_victims'] = agg_data['dead'] + agg_data['injured']
    agg_data['severity_index'] = (agg_data['dead'] / agg_data['total_victims'] * 100).round(1)

    # Исключить регионы, где не было ни погибших, ни раненых
    result = agg_data[agg_data['total_victims'] > 0][['region', 'severity_index']].copy()

    return result


if __name__ == '__main__':
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print(f"\nВсего регионов в результате: {len(result)}")
