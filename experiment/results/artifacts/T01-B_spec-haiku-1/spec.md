# Спецификация: Анализ ДТП по регионам за 2023 год

## Входные данные

**accidents** (DataFrame):
- Обязателен: region, year, month, category, severity, accidents, dead, injured
- Год year может быть от 2019 и позже
- Может содержать данные за разные годы (не только 2023)

**population** (DataFrame):
- Обязателен: region, year, population
- Может быть неполным по регионам и годам
- Не используется в расчёте, но может быть присутствовать

## Требования (EARS)

### Фильтрация
WHEN входные данные accidents содержат записи за разные годы,
THE SYSTEM SHALL отфильтровать только записи с year = 2023.

### Агрегация по регионам
WHEN в accidents имеется несколько записей на один регион за 2023 год (разные месяцы, категории, степени тяжести),
THE SYSTEM SHALL для каждого региона вычислить:
- **accidents**: сумма всех значений в колонке accidents за 2023 год
- **dead**: сумма всех значений в колонке dead за 2023 год

### Обработка регионов без ДТП в 2023 году
IF в accidents нет данных по какому-либо региону за 2023 год,
THEN этот регион не должен появиться в результате.

### Обработка пропусков
IF в data присутствуют пустые значения (NaN, None) в колонках accidents или dead,
THE SYSTEM SHALL обработать их как 0.

### Сортировка результата
WHEN все агрегации выполнены,
THE SYSTEM SHALL отсортировать результат:
1. Первичный ключ: accidents (по убыванию, т.е. большие значения первыми)
2. Вторичный ключ: region (по алфавиту, А-Я)

### Выходные столбцы
THE SYSTEM SHALL вернуть DataFrame с ровно тремя столбцами в следующем порядке:
1. **region** (string) — название региона
2. **accidents** (int) — общее количество ДТП в 2023 году
3. **dead** (int) — общее количество погибших в 2023 году

### Граничные случаи
- IF accidents пуста, THE SYSTEM SHALL вернуть пустой DataFrame с правильными колонками и типами
- IF в accidents нет данных за 2023 год, THE SYSTEM SHALL вернуть пустой DataFrame с правильными колонками и типами
- IF несколько регионов имеют одинаковое количество ДТП, THE SYSTEM SHALL сохранить их порядок по названию региона

## Интерфейс

```python
def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет количество ДТП и погибших по регионам в 2023 году.
    
    Args:
        accidents: DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
        population: DataFrame с колонками region, year, population (не используется)
    
    Returns:
        DataFrame с колонками [region, accidents, dead], отсортированный по accidents (убыв.), 
        затем по region (возрастание). Типы: region=object, accidents=int64, dead=int64
    """
```

## Примеры значений

Для 2023 года:
- accidents: целые числа >= 0
- dead: целые числа >= 0
- region: string (русский текст)
