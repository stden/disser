#import "../../typst/template.typ": gost
#show: gost

#heading(level: 1, numbering: none)[ВВЕДЕНИЕ]
#figure(table([Введение]), caption: [Вводная таблица]) <tab:intro>

= Первая глава
Из первой главы в приложение: @tab:appendix[таблица]; @fig:appendix[рисунок].

Из первой главы во вторую: @tab:second[таблица]; @fig:second[рисунок].

Из первой главы во введение: @tab:intro[таблица].

#figure(table([Первая глава]), caption: [Таблица первой главы]) <tab:first>
#figure(rect(), caption: [Рисунок первой главы]) <fig:first>

= Вторая глава
Из второй главы в первую: @tab:first[таблица]; @fig:first[рисунок].

#figure(table([Вторая глава]), caption: [Таблица второй главы]) <tab:second>
#figure(rect(), caption: [Рисунок второй главы]) <fig:second>

#heading(level: 1, numbering: none)[ЗАКЛЮЧЕНИЕ]
#figure(table([Заключение]), caption: [Заключительная таблица]) <tab:conclusion>

#heading(level: 1, numbering: none)[ПРИЛОЖЕНИЕ А. Проверка ссылок]
Из приложения в первую главу: @tab:first[таблица]; @fig:first[рисунок].

Из приложения в заключение: @tab:conclusion[таблица].

Внутри приложения: @tab:appendix[таблица]; @fig:appendix[рисунок].

#figure(table([Приложение]), caption: [Таблица приложения]) <tab:appendix>
#figure(rect(), caption: [Рисунок приложения]) <fig:appendix>
