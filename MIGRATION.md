# Инструкция по миграции на новую структуру проекта

Данный документ описывает необходимые изменения для перехода на новую организованную структуру проекта диссертации.

## Изменения в файлах TeX

### Обновление путей в файле dissertation.tex

Для корректной работы с новой структурой проекта необходимо обновить пути к включаемым файлам в основных файлах диссертации и автореферата.

#### Пример для dissertation.tex

Изменить:
```tex
\input{section1}
\input{section2}
\input{section3}
\input{section4}
```

На:
```tex
\input{chapters/section1}
\input{chapters/section2}
\input{chapters/section3}
\input{chapters/section4}
```

#### Пример для autoref.tex

Изменить:
```tex
\input{section1q}
\input{section2q}
\input{section3q}
\input{section4q}
```

На:
```tex
\input{chapters/section1q}
\input{chapters/section2q}
\input{chapters/section3q}
\input{chapters/section4q}
```

### Обновление путей к изображениям

В файлах, которые используют изображения, необходимо обновить пути к файлам изображений:

Изменить:
```tex
\includegraphics{image.png}
```

На:
```tex
\includegraphics{images/image.png}
```

### Обновление ссылок на дополнительные материалы

Для ссылок на файлы в директории references:

Изменить:
```tex
\input{dsl_sources}
```

На:
```tex
\input{references/dsl_sources}
```

## Использование новой структуры без изменения исходных файлов

Если вы не хотите изменять пути во всех файлах, можно использовать символические ссылки (symlinks) для сохранения обратной совместимости:

### В Linux:

```bash
# Создание символических ссылок в корневой директории на файлы в поддиректориях
for file in chapters/*.tex; do
  ln -s "$file" ./$(basename "$file")
done

for file in images/*.png images/*.jpg; do
  ln -s "$file" ./$(basename "$file")
done

for file in references/*.tex; do
  ln -s "$file" ./$(basename "$file")
done
```

### В Windows:

```cmd
REM Создание символических ссылок в корневой директории на файлы в поддиректориях
for %f in (chapters\*.tex) do mklink "%~nxf" "%f"
for %f in (images\*.png images\*.jpg) do mklink "%~nxf" "%f"
for %f in (references\*.tex) do mklink "%~nxf" "%f"
```

## Сборка с новой структурой

Для сборки проекта с новой структурой рекомендуется использовать новые скрипты:

```bash
# В Linux
./scripts/build_all.sh

# В Windows
scripts\build_all.cmd
```

Эти скрипты учитывают новую структуру проекта и создают все PDF файлы в директории `build/`.