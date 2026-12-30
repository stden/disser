# Спецификация: Смертность в ДТП на 100 тыс. населения

## Входные данные

- **accidents**: pandas.DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
- **population**: pandas.DataFrame с колонками region, year, population

## Выходные данные

pandas.DataFrame с колонками:
- **region**: строка (название региона)
- **dead_per_100k**: float64, округленное до 2 знаков после запятой

## Требования

### Фильтрация данных

1. WHEN входные DataFrame получены, THE SYSTEM SHALL отфильтровать accidents только за год 2023
2. WHEN входные DataFrame получены, THE SYSTEM SHALL отфильтровать population только за год 2023
3. WHEN region есть в accidents за 2023, но отсутствует в population за 2023, THE SYSTEM SHALL исключить этот регион из результатов
4. WHERE есть данные в accidents за 2023 и population за 2023 для региона, THE SYSTEM SHALL включить этот регион в обработку

### Расчеты

5. WHEN обработанные данные за регион и год получены, THE SYSTEM SHALL суммировать все значения из колонки `dead` по этому региону за 2023 год
6. WHEN суммарное число погибших и население получены для региона, THE SYSTEM SHALL рассчитать смертность по формуле: (число_погибших / население) * 100000
7. WHEN смертность рассчитана, THE SYSTEM SHALL округлить значение до 2 знаков после запятой (используя стандартное математическое округление)
8. IF смертность равна 0, THE SYSTEM SHALL вывести 0.0 (не пропускать нули)

### Сортировка и выборка

9. WHEN смертность рассчитана для всех регионов, THE SYSTEM SHALL отсортировать результаты по убыванию `dead_per_100k`
10. WHEN регионы имеют равную смертность, THE SYSTEM SHALL дополнительно отсортировать по названию региона в алфавитном порядке (возрастание)
11. WHEN результаты отсортированы, THE SYSTEM SHALL выбрать первые 5 строк (top-5 регионов)
12. IF в результатах менее 5 регионов (например, 3 региона имеют данные), THE SYSTEM SHALL вернуть все имеющиеся регионы

### Обработка граничных случаев

13. WHERE population = 0, THE SYSTEM SHALL обработать деление на ноль (вернуть NaN или пропустить регион на этапе фильтрации)
14. WHERE dead = NaN или NULL, THE SYSTEM SHALL обработать как 0
15. WHERE population = NaN или NULL, THE SYSTEM SHALL исключить регион из результатов

## Интерфейс функции

```python
def solve(accidents, population):
    """
    Args:
        accidents: pandas.DataFrame
        population: pandas.DataFrame
    
    Returns:
        pandas.DataFrame with columns [region, dead_per_100k], sorted as specified,
        top 5 rows or less if fewer regions qualify
    """
    pass
```

## Порядок строк в результате

По убыванию `dead_per_100k`, при равенстве — по названию региона (алфавитный порядок).
