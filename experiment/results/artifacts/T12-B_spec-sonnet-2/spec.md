# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> DataFrame` со столбцами `category`, `injured_per_accident`.
- Строки отсортированы по `injured_per_accident` по убыванию, при равенстве — по `category` по возрастанию. Индекс сброшен.
- Показатель округляется до 2 знаков.

## Требования
1. WHEN вызывается solve, THE SYSTEM SHALL отобрать строки с year от 2022 до 2023 включительно.
2. THE SYSTEM SHALL приводить accidents, injured и year к числам; нечисловые значения становятся NaN.
3. IF в accidents или injured пропуск, THEN THE SYSTEM SHALL считать его нулём; IF пропущены category или year, THEN THE SYSTEM SHALL исключить строку.
4. WHEN считается показатель категории, THE SYSTEM SHALL брать sum(injured) / sum(accidents) по всем строкам категории (взвешенное среднее, не среднее по строкам).
5. THE SYSTEM SHALL оставлять только категории с sum(accidents) >= 100.
6. IF sum(accidents) = 0, THEN категория не попадает в результат (порог не пройден).
7. IF подходящих категорий нет, THEN THE SYSTEM SHALL вернуть пустой DataFrame с теми же столбцами.
8. THE SYSTEM SHALL учитывать все регионы входных данных; population не влияет на результат.
