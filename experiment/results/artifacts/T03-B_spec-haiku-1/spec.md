# Спецификация расчета тяжести последствий ДТП

## Требования (EARS нотация)

### Основной расчет
- **WHEN** система получает таблицу accidents содержащую данные ДТП по регионам за несколько периодов
- **THE SYSTEM SHALL** агрегировать данные по регионам, суммируя столбцы dead (погибшие) и injured (раненые) за весь период наблюдений

### Расчет индекса тяжести
- **WHEN** для региона рассчитаны суммарные значения погибших и раненых
- **THE SYSTEM SHALL** вычислить индекс тяжести по формуле: severity_index = (dead / (dead + injured)) × 100
- **THE SYSTEM SHALL** округлить результат до одного десятичного знака (round(..., 1))

### Фильтрация регионов
- **WHEN** в регионе сумма (dead + injured) равна нулю
- **THE SYSTEM SHALL** исключить этот регион из результата

### Обработка пропусков и граничных случаев
- **IF** значение dead или injured содержит NaN
- **THEN THE SYSTEM SHALL** обработать его как 0
- **IF** dead = 0 и injured > 0
- **THEN THE SYSTEM SHALL** вернуть severity_index = 0.0 (деление 0 на положительное число)
- **IF** dead > 0 и injured = 0
- **THEN THE SYSTEM SHALL** вернуть severity_index = 100.0 (все погибшие, нет раненых)

## Интерфейс

### Входные данные
- `accidents`: pandas.DataFrame с колонками [region, year, month, category, severity, accidents, dead, injured]
- `population`: pandas.DataFrame (не используется в текущем расчете)

### Выходные данные
- pandas.DataFrame с колонками:
  - `region` (str): название региона
  - `severity_index` (float): индекс тяжести с одним десятичным знаком

### Порядок результатов
- Строки отсортированы по уникальным регионам в порядке их первого появления в исходной таблице

### Функция
```python
def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает индекс тяжести ДТП (погибшие / (погибшие + раненые) × 100) для каждого региона.
    
    Args:
        accidents: DataFrame с данными ДТП
        population: DataFrame с данными о населении (не используется)
    
    Returns:
        DataFrame с колонками [region, severity_index]
    """
```

## Примеры

Если регион имеет за весь период:
- dead = 10, injured = 90 → severity_index = 10 / 100 × 100 = 10.0
- dead = 0, injured = 50 → severity_index = 0 / 50 × 100 = 0.0
- dead = 25, injured = 0 → severity_index = 25 / 25 × 100 = 100.0
- dead = 0, injured = 0 → регион исключается
