# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (region, year, population) — pandas.DataFrame.
- Функция `solve(accidents, population)` возвращает DataFrame со столбцами `region`, `dead_per_100k`.
- Порядок: по убыванию `dead_per_100k`, при равенстве — по `region` по возрастанию. Индекс 0..n-1. Округления нет.

## Требования
1. WHEN считается смертность, THE SYSTEM SHALL брать только строки с year = 2023 из обеих таблиц.
2. THE SYSTEM SHALL суммировать `dead` по региону за 2023 год по всем строкам (месяцы, категории, тяжесть).
3. IF значение `dead` пропущено, THEN THE SYSTEM SHALL считать его равным 0.
4. WHEN регион есть в населении 2023 с population > 0, но не имеет строк ДТП за 2023, THE SYSTEM SHALL считать его погибших равными 0 и включать в расчёт.
5. IF у региона нет данных о населении за 2023, population пропущено или ≤ 0, THEN THE SYSTEM SHALL исключить регион из расчёта (в т.ч. из среднего).
6. IF в населении за 2023 несколько строк одного региона, THEN THE SYSTEM SHALL использовать первое непропущенное значение.
7. THE SYSTEM SHALL вычислять dead_per_100k = dead / population * 100000.
8. THE SYSTEM SHALL вычислять среднее как простое среднее dead_per_100k по включённым регионам (без весов).
9. THE SYSTEM SHALL вернуть только регионы со смертностью строго выше среднего.
10. IF нет подходящих регионов, THEN THE SYSTEM SHALL вернуть пустой DataFrame с указанными столбцами.
