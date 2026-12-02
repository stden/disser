# Спецификация: смертность в ДТП на 100 тыс. населения, 2023 год

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (region, year, population) — pandas.DataFrame.
- Функция `solve(accidents, population)` возвращает DataFrame со столбцами строго `region`, `dead_per_100k` (в таком порядке), индекс 0..n-1.
- Порядок строк: `dead_per_100k` по убыванию, при равенстве — `region` по возрастанию (алфавитно). Не более 5 строк.
- Округление: до двух знаков после расчёта; сортировка выполняется по округлённому значению.
- Входные DataFrame не изменяются.

## Требования (EARS)
1. WHEN вычисляется показатель, THE SYSTEM SHALL использовать только строки accidents с year = 2023 и строки population с year = 2023.
2. WHEN для региона есть строки accidents за 2023, THE SYSTEM SHALL суммировать `dead` по всем строкам региона (все месяцы, категории, степени тяжести).
3. WHEN региону соответствует население P > 0 за 2023, THE SYSTEM SHALL вычислить dead_per_100k = round(sum_dead / P * 100000, 2).
4. IF в population нет строки региона за 2023, или population пропущено (NaN), или population ≤ 0, THEN THE SYSTEM SHALL исключить регион из результата.
5. IF значение `dead` пропущено (NaN) или нечисловое, THEN THE SYSTEM SHALL считать его равным 0.
6. IF регион имеет население за 2023, но в accidents нет строк за 2023, THEN THE SYSTEM SHALL не включать его (данных о ДТП нет).
7. IF в population несколько строк региона за 2023, THEN THE SYSTEM SHALL использовать последнюю по порядку строку с допустимым значением.
8. IF region пропущен (NaN) в любой из таблиц, THEN THE SYSTEM SHALL игнорировать такую строку. Названия регионов сравниваются после удаления пробелов по краям.
9. WHEN регионов больше пяти, THE SYSTEM SHALL вернуть пять с наибольшим показателем; IF меньше пяти — все имеющиеся; IF нет ни одного — пустой DataFrame с теми же столбцами.
