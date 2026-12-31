import pandas as pd


def solve(accidents, population):
    # Группируем по регионам и суммируем погибших и раненых за весь период
    regional_stats = accidents.groupby('region')[['dead', 'injured']].sum()

    # Вычисляем индекс тяжести: погибшие / (погибшие + раненые) × 100
    # Исключаем регионы, где нет ни погибших, ни раненых
    regional_stats['total'] = regional_stats['dead'] + regional_stats['injured']
    regional_stats = regional_stats[regional_stats['total'] > 0]

    regional_stats['severity_index'] = (
        regional_stats['dead'] / regional_stats['total'] * 100
    ).round(1)

    # Возвращаем результат с нужными столбцами
    result = regional_stats[['severity_index']].reset_index()
    return result[['region', 'severity_index']]
