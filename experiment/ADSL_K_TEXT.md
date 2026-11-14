# Текстовый синтаксис ADSL-K

Модуль `adsl_k_text.py` задаёт самостоятельную текстовую форму существующего
абстрактного синтаксического дерева (AST) ADSL-K. Имена операций, условия,
арифметические выражения и вызовы функций разбираются собственным лексическим
и синтаксическим анализатором. Python-код и `eval` не используются.

Семантика предметных конструкций, статическая проверка и исполнение остаются
в `adsl_k.py`, `adsl_check.py` и `adsl_run.py`. Реестр `KNOWLEDGE` не меняется.
Трансляция сама по себе не подтверждает правильность решения задачи.

Пример программы:

```text
a = filter accidents where year == 2023 and month in_set summer
g = group a by (region) aggregate dead = sum(dead), injured = sum(injured)
m = metric g severity column risk
d = derive m doubled = (risk * 2), adjusted = (doubled + 1)
output d (region, adjusted) sort (adjusted desc, region asc) limit 3
```

Каждая команда занимает одну строку. Пустые строки и комментарии от `#` до конца
строки разрешены. Последняя непустая команда — единственный `output`.
Порядок команд, агрегатов, вычисляемых и оконных столбцов сохраняется.

| Команда | Форма |
|---|---|
| Фильтр | `a = filter accidents where year == 2023 and month in_set summer` |
| Группировка | `g = group a by (region) aggregate dead = sum(dead), injured = sum(injured)` |
| Соединение | `j = join g with p on (region) how inner` |
| Предметный показатель | `m = metric j social_risk column risk` |
| Вычисление столбцов | `d = derive m x = (dead + injured), y = share_pct(dead, x)` |
| Оконные функции | `w = window d rk = rank() order (risk desc, region asc), total = sum(dead) partition ()` |
| Отбор и переименование | `s = select d (region, risk as value)` |
| Вывод | `output s (region, value) sort (value desc, region asc) limit 5` |

В группировке `by` можно опустить; `by ()` задаёт явно пустой список ключей.
В соединении `on` и `how` необязательны, если это допускает прежний валидатор;
например, `join a with b how cross` передаёт соединение без ключей.
У `metric` необязательная часть `column` задаёт поле `col`; без неё поле
отсутствует в AST. У оконных функций аргумент задаёт `col`; `partition (...)`
и `order (...)` передаются только при явном присутствии. `window a ()` сохраняет
существующую операцию без новых столбцов.

У `output` список столбцов, `sort` и `limit` необязательны. Явные `()`, `limit 0`
и `limit null` сохраняются. Отрицательное целое значение `limit` также
передаётся прежнему интерпретатору, который применяет `DataFrame.head`.
Транслятор не заменяет такие значения своими соглашениями.

В условиях доступны `==`, `!=`, `>`, `>=`, `<`, `<=`, `in`, `in_set`,
`above_threshold`. Для `in` используется список констант: `year in [2022, 2023]`.
Предметные имена можно писать непосредственно: `month in_set summer`,
`population above_threshold large_region`.

Выражения поддерживают обычный приоритет: сравнения, сложение и вычитание,
умножение и деление. Бинарные операции ассоциативны влево. Скобки позволяют
задать другое дерево; форматирование явно расставляет скобки и сохраняет AST.
Доступны функции `round`, `abs`, `if`, `change_pct`, `share_pct`.
Проверку числа и типов аргументов выполняет прежний валидатор.

Имена столбцов внутри выражений обозначают ссылки, а строки в двойных кавычках —
константы: `dead` и `"dead"` различаются. Ссылка на столбец со сложным или
зарезервированным именем записывается как `column("сложное имя")`.
В остальных позициях такое имя достаточно заключить в двойные кавычки.
Строки и их escape-последовательности имеют правила JSON. Числа, отрицательный
ноль, `NaN`, `Infinity`, `-Infinity` сохраняются; фильтры также допускают
константы `true`, `false`, `null` и списки. Их применимость проверяет ADSL-K.

В `select` элемент `dead` соответствует строке AST, `dead as renamed` — объекту
с `col` и `as`, а `column(dead)` — объекту только с `col`. Это различие необходимо
для точного восстановления исходного дерева.

Публичные функции:

```python
source = format_program(program)  # AST → детерминированный текст
program = parse_program(source)   # текст → AST, без семантической проверки
```

`parse_program(format_program(ast))` восстанавливает представимый AST, включая
наличие необязательных полей. Комментарии и исходное оформление текста не
восстанавливаются. Неизвестные поля AST или непредставимые структуры приводят
к `ValueError`, а не отбрасываются. Синтаксические ошибки представлены
`TextSyntaxError` с номером строки и позицией. В CLI ошибка даёт код 1 и сообщение
в stderr; неправильные аргументы командной строки — код 2.

Из корня репозитория:

```bash
python3 experiment/adsl_k_text.py from-json experiment/reference_programs_k/E02.json > program.adslk
python3 experiment/adsl_k_text.py to-json program.adslk > restored.json
python3 experiment/adsl_k_text.py check program.adslk
python3 experiment/adsl_k_text.py run program.adslk experiment/data/sample
python3 -m pytest experiment/test_adsl_k_text.py -q
```

Первые две команды используют только стандартную библиотеку. Для `check`,
`run` и тестов нужны зависимости прежнего исполнителя: pandas и NumPy.
Проверка выполнена на Python 3.14.4, pandas 3.1.1, NumPy 2.5.4.

Тесты сопоставляют AST всех десяти эталонов и результаты их исполнения на
`sample` и `holdout`, отдельно проверяют независимые программы, порядок
вычислений, константы, пропуски, необязательные поля, ошибки и CLI. Эти проверки
подтверждают сохранение поведения при трансляции; новых решений ИИ они не создают.

Последующее измерение объёма сохранённых программ запускается отдельно:

```bash
python3 experiment/measure_compactness.py
python3 -m pytest experiment/test_adsl_k_text.py experiment/test_measure_compactness.py -q
```

Команда создаёт только новые `experiment/derived/compactness.json` и
`experiment/derived/compactness.md`. Отчёт включает все 120 записей второй серии,
40 текстов условия `K_C_dsl` и отдельно десять эталонов; исходы исторических
прогонов сохраняются как метаданные. Счётчик лексем импортируется из `harness.py`.
Это последующее перекодирование (*post-hoc re-encoding*), а не новый прогон ИИ.
