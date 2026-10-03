---
name: latex-to-typst
description: Использовать при конвертации любых LaTeX-файлов проекта (autoref.tex, section*q.tex, дополнительные документы) в Typst, а также при запросах «переведи в Typst», «конвертируй .tex». Содержит выверенный контракт соответствий LaTeX → Typst 0.14.
---

# Конвертация LaTeX → Typst (контракт проекта)

Содержимое переносить ПОЛНОСТЬЮ, абзац в абзац: не сокращать, не пересказывать, не «улучшать».

## Структура

| LaTeX | Typst |
|---|---|
| `\section{X}` | `= X` (только в обёртке главы) |
| `\subsection{X}` | `== X` |
| `\subsubsection{X}` | `=== X` |
| `\subsection*{Выводы}` | `#heading(level: 2, numbering: none, outlined: false)[Выводы]` |
| `% коммент` | `// коммент` (сохранять) |
| `\label`, `\newpage` | опустить |

## Текст

| LaTeX | Typst |
|---|---|
| `\textbf{X}` / `\textit{X}` | `*X*` / `_X_` |
| `<<X>>` | `«X»` |
| `---` / `--` (диапазон) | `—` / `–` |
| `~` и `\,` (инициалы) | `~` |
| babel `"=` | дефис |
| `\%` | `%` |
| itemize / enumerate | `- ` / `+ ` |

## Математика

- `\[...\]` → `$ ... $` (пробелы внутри долларов); `$...$` → `$...$`.
- `\langle \rangle` → `chevron.l chevron.r`; `\to` → `->`; `\in` → `in`; `\subseteq` → `subset.eq`; `\times` → `times`; `\frac{a}{b}` → `a/b`.
- Индексы: `X_{abc}` → `X_(abc)`; степени `2^{C}` → `2^C`.
- КРИТИЧНО: многобуквенные идентификаторы (`goal`, `Meta`) дают ошибку «unknown variable» — писать `italic("goal")_i`.
- `\{ \}` множеств → `{ }` (в математике Typst это литералы).
- `cases` → `cases(...)` с ветвями через запятую.

## Таблицы

`tabular{|l|c|c|}` → `#figure(table(columns: 3, align: (left, center, center), table.header([*A*], [*B*], [*C*]), [..], ...), caption: [...])`.

## Проверка

Каждый сконвертированный файл прогонять через тестовую обёртку с шаблоном (`#import "template.typ": gost`, `#show: gost`, `#include`) и `typst compile`; сверить полноту с исходником абзац в абзац.
