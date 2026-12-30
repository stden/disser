# Спецификация: ДТП на 10 тыс. населения по степеням тяжести

## Интерфейс

**Входы:**
- `accidents`: pandas.DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
- `population`: pandas.DataFrame с колонками region, year, population

**Выходы:**
- pandas.DataFrame с колонками: severity, accidents_per_10k
- Тип данных: severity — str, accidents_per_10k — float64
- Порядок строк: по severity в порядке появления в исходных данных (сортировка не гарантирована, но согласована с input)
- Округление: accidents_per_10k округляется до 3 десятичных знаков (3 знака после запятой)

## Требования (EARS)

### Фильтрация по году
- **WHEN** функция вызвана
- **THE SYSTEM SHALL** отфильтровать из accidents только записи с year == 2023

### Фильтрация по наличию данных о населении
- **WHEN** обрабатываются записи accidents за 2023 год
- **THE SYSTEM SHALL** исключить из расчёта записи из регионов, для которых отсутствует запись в population с year == 2023
- **WHEN** регион в accidents за 2023 год, но отсутствует в population за 2023 год
- **THE SYSTEM SHALL** не учитывать ДТП этого региона

### Агрегация по severity
- **WHEN** требуется рассчитать метрику
- **THE SYSTEM SHALL** сгруппировать остающиеся записи accidents по полю severity
- **THE SYSTEM SHALL** для каждой группы severity просуммировать значения в колонке accidents

### Расчёт населения
- **WHEN** требуется рассчитать метрику
- **THE SYSTEM SHALL** просуммировать population для всех регионов, которые есть в population за 2023 год
- **WHEN** в population.csv для 2023 года нет регионов
- **THEN** суммарное население = 0

### Расчёт метрики
- **WHEN** суммарное население > 0
- **THE SYSTEM SHALL** для каждой severity рассчитать: (сумма_accidents_этой_severity / суммарное_население) * 10000
- **WHEN** суммарное население == 0
- **THEN** THE SYSTEM SHALL** вернуть результирующий DataFrame с колонками severity и accidents_per_10k, но со значениями NaN (не производить деление на 0)

### Обработка пропусков
- **WHEN** в accident.csv нет записей за 2023 год
- **THEN** THE SYSTEM SHALL** вернуть пустой DataFrame с правильными колонками
- **WHEN** в population.csv нет данных за 2023 год
- **THEN** суммарное население = 0 и accidents_per_10k = NaN для всех severity

### Округление
- **WHEN** рассчитано значение accidents_per_10k
- **THE SYSTEM SHALL** округлить его до 3 десятичных знаков (np.round(..., 3))

### Структура выхода
- **WHEN** расчёт завершён
- **THE SYSTEM SHALL** вернуть DataFrame с колонками [severity, accidents_per_10k]
- **THE SYSTEM SHALL** содержать одну строку для каждой unique severity, найденной в отфильтрованных данных
- **WHEN** severity не появляется в отфильтрованных данных
- **THEN** строка для этой severity не включается в результат
