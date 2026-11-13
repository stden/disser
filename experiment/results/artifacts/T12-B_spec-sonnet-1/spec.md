# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Выход: DataFrame со столбцами `category`, `injured_per_accident`; индекс 0..n-1.
- Показатель = sum(injured) / sum(accidents) по категории (взвешенное среднее, не среднее по строкам), округление до 2 знаков.
- Порядок: по убыванию округлённого показателя, при равенстве — по category по возрастанию.

## Требования (EARS)
1. WHEN вызывается solve THE SYSTEM SHALL отобрать строки с year от 2022 до 2023 включительно.
2. WHEN accidents или injured содержат пропуски или нечисловые значения THE SYSTEM SHALL трактовать их как 0.
3. IF category пропущена THEN THE SYSTEM SHALL исключить такую строку.
4. WHEN строки сгруппированы по category THE SYSTEM SHALL просуммировать accidents и injured.
5. IF суммарное число ДТП категории за 2022–2023 меньше 100 THEN THE SYSTEM SHALL исключить категорию (порог включительно: ≥100 остаётся).
6. THE SYSTEM SHALL вычислить injured_per_accident = sum(injured)/sum(accidents) и округлить до двух знаков.
7. THE SYSTEM SHALL отсортировать по убыванию округлённого показателя, затем по category по возрастанию.
8. IF после фильтрации данных нет THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
9. THE SYSTEM SHALL не изменять входные DataFrame.
