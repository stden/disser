# Спецификация
## Интерфейс
- Вход: accidents (region, year, month, category, severity, accidents, dead, injured), population (не используется).
- Выход: DataFrame со столбцами month (int 1–12), dead_cumulative (int); 12 строк, по возрастанию month. Округление не требуется (целые).
## Требования
1. WHEN вызывается solve THE SYSTEM SHALL учитывать только строки с year == 2023, по всем регионам (вся страна).
2. THE SYSTEM SHALL суммировать dead по каждому месяцу и вернуть накопленную сумму по месяцам 1..12.
3. IF в месяце нет строк THEN THE SYSTEM SHALL считать его вклад равным 0 и всё равно вывести месяц (кумулятив переносится).
4. IF dead пропущен или нечисловой THEN THE SYSTEM SHALL считать его 0.
5. IF month вне 1–12 или пропущен THEN THE SYSTEM SHALL игнорировать строку.
6. IF данных за 2023 нет THEN THE SYSTEM SHALL вернуть 12 строк с нулями.
7. THE SYSTEM SHALL не фильтровать по severity и category (dead берётся из всех строк) и не изменять входные данные.
