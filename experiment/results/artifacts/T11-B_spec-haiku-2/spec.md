# Спецификация: Расчёт ДТП на 10 тыс. населения

## Входные данные

- **accidents**: pandas.DataFrame с колонками: region, year, month, category, severity, accidents, dead, injured
- **population**: pandas.DataFrame с колонками: region, year, population

## Выходные данные

- **DataFrame** с колонками: severity, accidents_per_10k (в порядке появления в исходных данных)

## Требования

### WHEN — Фильтрация по году
- WHEN accidents.year == 2023 THE SYSTEM SHALL отобрать только строки ДТП за 2023 год
- WHEN population.year == 2023 THE SYSTEM SHALL отобрать только регионы с данными о населении за 2023 год

### WHEN — Определение регионов для расчёта
- WHEN регион есть в accidents за 2023 И регион есть в population за 2023 THE SYSTEM SHALL включить этот регион в расчёт
- WHEN регион в accidents за 2023 НО отсутствует в population за 2023 THE SYSTEM SHALL исключить этот регион из расчёта

### WHEN — Агрегирование
- WHEN рассчитываем accidents_per_10k THE SYSTEM SHALL:
  - Суммировать accidents по severity (группировка по severity в accidents за 2023)
  - Суммировать population по всем включённым регионам (для year == 2023)

### IF — Формула расчёта
- IF severity имеет ДТП в 2023 году в регионах с данными о населении THEN 
  accidents_per_10k = (sum(accidents по severity) / sum(population всех регионов с данными)) * 10000

### WHEN — Округление
- WHEN рассчитана accidents_per_10k THE SYSTEM SHALL округлить результат до 3 знаков после запятой (используя стандартное округление)

### WHEN — Порядок строк результата
- WHEN формируется результат THE SYSTEM SHALL упорядочить по severity в порядке, как они появляются в исходных данных accidents за 2023

### WHEN — Пропуски и граничные случаи
- WHEN sum(population всех регионов с данными) == 0 THEN THE SYSTEM SHALL вернуть 0 для accidents_per_10k
- WHEN для данной severity нет ДТП в 2023 году THEN THE SYSTEM SHALL не включить эту severity в результат
- WHEN accidents.csv не содержит данных за 2023 год THEN THE SYSTEM SHALL вернуть пустой DataFrame с нужными колонками
- WHEN population.csv не содержит данных за 2023 год THEN THE SYSTEM SHALL вернуть пустой DataFrame с нужными колонками

## Интерфейс

```python
def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает число ДТП на 10 тыс. населения по каждой степени тяжести за 2023 год.
    
    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении
        
    Returns:
        DataFrame с колонками [severity, accidents_per_10k], 
        где accidents_per_10k округлена до 3 знаков
    """
```
