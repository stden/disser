# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> pandas.DataFrame`.
- Выход: столбцы `year`, `region`, `rank` (целые year, rank); строки по возрастанию year, затем rank; индекс 0..n-1.
- Округление не требуется.

## Требования (EARS)
1. WHEN расчёт запущен, THE SYSTEM SHALL суммировать `accidents` по каждой паре (year, region) — общее число ДТП.
2. WHEN суммы посчитаны, THE SYSTEM SHALL ранжировать регионы внутри каждого года по убыванию суммы, ранг начинается с 1.
3. IF суммы регионов равны, THEN THE SYSTEM SHALL дать меньший ранг региону, идущему раньше по алфавиту, так что ранги уникальны и последовательны.
4. WHEN ранги присвоены, THE SYSTEM SHALL оставить только строки с rank <= 3.
5. IF в году регионов меньше трёх, THEN THE SYSTEM SHALL вернуть все имеющиеся регионы этого года.
6. IF значение `accidents` пропущено (NaN), THEN THE SYSTEM SHALL считать его нулём; IF region или year пропущены, THEN THE SYSTEM SHALL исключить такую строку.
7. IF `accidents` пуст (нет строк), THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
8. Регион, у которого в году есть строки, участвует в ранжировании, даже если сумма равна 0.
9. Таблица `population` не влияет на результат.
