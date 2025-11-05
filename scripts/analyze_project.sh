#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_MANIFEST="$PROJECT_ROOT/tools/analyzer/Cargo.toml"

if command -v cargo >/dev/null 2>&1 && [ -f "$RUST_MANIFEST" ]; then
    if cargo run --quiet --manifest-path "$RUST_MANIFEST" --release -- --root "$PROJECT_ROOT" "$@"; then
        exit 0
    else
        echo "⚠️  Rust-анализатор завершился с ошибкой, используем bash-резерв." >&2
    fi
else
    echo "ℹ️  Rust окружение не обнаружено — запускаем bash-реализацию." >&2
fi

cd "$PROJECT_ROOT"

legacy_analyzer() {
    echo "🔍 АНАЛИЗ ДИССЕРТАЦИОННОГО ПРОЕКТА"
    echo "================================="
    date

    echo
    echo "📊 СТАТИСТИКА ПРОЕКТА:"
    echo "====================="

    echo "📄 LaTeX файлы:"
    find . -name "*.tex" | wc -l | xargs echo "  Всего .tex файлов:"
    ls -la *.tex 2>/dev/null | wc -l | xargs echo "  Файлы в корне:"
    find chapters/ -name "*.tex" 2>/dev/null | wc -l | xargs echo "  Файлы в chapters/:"
    find parts/ -name "*.tex" 2>/dev/null | wc -l | xargs echo "  Файлы в parts/:"

    echo
    echo "🖼️ Ресурсы:"
    find images/ -type f 2>/dev/null | wc -l | xargs echo "  Изображения:"
    find . -name "*.sh" | wc -l | xargs echo "  Скрипты сборки:"

    echo
    echo "📋 ОСНОВНЫЕ ФАЙЛЫ:"
    echo "=================="

    files=("dissertation.tex" "dissertation_.tex" "autoref.tex" "autorefq.tex" "metadata.tex")
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            size=$(wc -l < "$file")
            echo "  ✅ $file ($size строк)"
        else
            echo "  ❌ $file (отсутствует)"
        fi
    done

    echo
    echo "📚 АНАЛИЗ ГЛАВ:"
    echo "=============="

    for i in {1..4}; do
        echo "Глава $i:"
        if [ -f "section$i.tex" ]; then
            lines=$(wc -l < "section$i.tex")
            echo "  ✅ section$i.tex ($lines строк)"
            inputs=$(grep -c "\\\\input{" "section$i.tex" 2>/dev/null || echo "0")
            echo "    └─ Подключает $inputs файлов из parts/"
        else
            echo "  ❌ section$i.tex (отсутствует)"
        fi

        alt_versions=""
        for suffix in "_" "q"; do
            if [ -f "section$i$suffix.tex" ]; then
                alt_versions="$alt_versions section$i$suffix.tex"
            fi
        done
        if [ -n "$alt_versions" ]; then
            echo "    └─ Альт. версии:$alt_versions"
        fi

        if [ -d "parts/section$i" ]; then
            parts_count=$(find "parts/section$i" -name "*.tex" | wc -l)
            echo "    └─ Частей в parts/section$i: $parts_count"
        fi
    done

    echo
    echo "🔄 ПРОБЛЕМЫ СИНХРОНИЗАЦИИ:"
    echo "========================="

    echo "Дублирующиеся файлы (корень vs chapters/):"
    for file in section*.tex; do
        if [ -f "$file" ] && [ -f "chapters/$file" ]; then
            size1=$(wc -l < "$file")
            size2=$(wc -l < "chapters/$file")
            if [ "$size1" != "$size2" ]; then
                echo "  ⚠️  $file: корень($size1) != chapters($size2)"
            else
                echo "  ✅ $file: размеры совпадают"
            fi
        fi
    done

    echo
    echo "🚨 ПРОБЛЕМЫ ПУТЕЙ:"
    echo "================="

    main_files=("dissertation.tex" "dissertation_.tex" "autoref.tex")
    for file in "${main_files[@]}"; do
        if [ -f "$file" ]; then
            echo "📄 $file:"
            grep "\\\\input{" "$file" | while read -r line; do
                path=$(echo "$line" | sed 's/.*\\input{\([^}]*\)}.*/\1/')
                if [[ "$path" == section*.tex ]]; then
                    if [ ! -f "$path" ]; then
                        echo "  ❌ Не найден: $path"
                    else
                        echo "  ✅ Найден: $path"
                    fi
                fi
            done

            wrong_images=$(grep "\\\\includegraphics{[^/]*\\." "$file" | grep -v "images/" || true)
            if [ -n "$wrong_images" ]; then
                echo "  ⚠️  Неправильные пути к изображениям:"
                echo "$wrong_images" | sed 's/^/    /'
            fi
        fi
    done

    echo
    echo "🛠️ СОСТОЯНИЕ АВТОМАТИЗАЦИИ:"
    echo "============================"

    echo "Скрипты сборки:"
    scripts=("scripts/build_all.sh" "scripts/autoref.sh" "scripts/d.sh")
    for script in "${scripts[@]}"; do
        if [ -f "$script" ]; then
            if [ -x "$script" ]; then
                echo "  ✅ $script (исполняемый)"
            else
                echo "  ⚠️  $script (не исполняемый)"
            fi
        else
            echo "  ❌ $script (отсутствует)"
        fi
    done

    echo "CI/CD конфигурация:"
    ci_files=(".gitlab-ci.yml" "bitbucket-pipelines.yml" ".github/workflows/latex-build.yml")
    for ci_file in "${ci_files[@]}"; do
        if [ -f "$ci_file" ]; then
            echo "  ✅ $ci_file"
        else
            echo "  ❌ $ci_file"
        fi
    done

    echo
    echo "📝 РЕКОМЕНДАЦИИ:"
    echo "==============="

    recommendations=()
    duplicates_found=false
    for file in section*.tex; do
        if [ -f "$file" ] && [ -f "chapters/$file" ]; then
            duplicates_found=true
            if [ "$(wc -l < "$file")" != "$(wc -l < "chapters/$file")" ]; then
                recommendations+=("🔄 Завершить миграцию структуры - удалить дубли из корня")
                break
            fi
        fi
    done

    for file in dissertation.tex autoref.tex; do
        if [ -f "$file" ]; then
            wrong_paths=$(grep "\\\\includegraphics{[^/]*\\." "$file" | grep -v "images/" | wc -l)
            if [ "$wrong_paths" -gt 0 ]; then
                recommendations+=("🖼️ Исправить пути к изображениям в $file")
                break
            fi
        fi
    done

    for script in scripts/*.sh; do
        if [ -f "$script" ] && [ ! -x "$script" ]; then
            recommendations+=("⚙️ Сделать скрипты исполняемыми: chmod +x scripts/*.sh")
            break
        fi
    done

    if [ ${#recommendations[@]} -eq 0 ]; then
        echo "✅ Критических проблем не обнаружено!"
    else
        echo "Приоритетные задачи:"
        for rec in "${recommendations[@]}"; do
            echo "  $rec"
        done
    fi

    echo
    echo "📊 КОМАНДЫ ДЛЯ БЫСТРОЙ ДИАГНОСТИКИ:"
    echo "===================================="
    echo "# Тест сборки основных файлов:"
    echo "pdflatex -interaction=nonstopmode autoref.tex"
    echo "pdflatex -interaction=nonstopmode dissertation.tex"
    echo
    echo "# Поиск ошибок в логах:"
    echo "grep -i 'error\\|emergency' build/*.log"
    echo
    echo "# Статистика содержания:"
    echo "texcount section*.tex"
    echo
    echo "# Проверка ссылок:"
    echo "grep -n 'ref{' section*.tex | head -10"

    echo
    echo "✅ Анализ завершен: $(date)"
    echo "📋 Следующий шаг: создать GitHub Issues на основе найденных проблем"
}

legacy_analyzer
