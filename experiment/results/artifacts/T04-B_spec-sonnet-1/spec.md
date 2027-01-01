# Спецификация: изменение числа ДТП 2023 к 2022 по регионам

## Интерфейс
- Вход: `accidents` (DataFrame: region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> DataFrame`.
- Выход: столбцы `region`, `change_pct` (именно в таком порядке), по одной строке на регион.
- Порядок строк: по `region` по возрастанию (лексикографически); индекс 0..n-1.
- Округление: до одного знака, половина — от нуля (round half away from zero).

## Требования (EARS)
1. WHEN вычисляется число ДТП региона за год, THE SYSTEM SHALL суммировать столбец `accidents` по всем строкам этого региона и года (все месяцы, категории, степени тяжести).
2. WHEN для региона есть число ДТП за 2022 и за 2023, THE SYSTEM SHALL вычислить change_pct = (ДТП2023 − ДТП2022) / ДТП2022 × 100 и округлить до одного знака.
3. IF у региона нет ни одной строки за 2022 или за 2023, THEN THE SYSTEM SHALL исключить регион из результата.
4. IF сумма ДТП региона за 2022 равна 0, THEN THE SYSTEM SHALL исключить регион (деление на ноль недопустимо).
5. IF значение `accidents` пропущено (NaN) или нечисловое, THEN THE SYSTEM SHALL не учитывать его в сумме; IF в строке нет `region` или `year`, THEN THE SYSTEM SHALL её игнорировать.
6. WHEN `year` хранится как строка или float, THE SYSTEM SHALL привести его к целому.
7. WHEN название региона содержит ведущие/хвостовые пробелы, THE SYSTEM SHALL убрать их до группировки.
8. IF ДТП 2023 равно 0 при положительном ДТП 2022, THEN THE SYSTEM SHALL вернуть −100.0.
9. IF ни один регион не подходит, THEN THE SYSTEM SHALL вернуть пустой DataFrame со столбцами region, change_pct.
10. THE SYSTEM SHALL не использовать `population` и не изменять входные данные.
