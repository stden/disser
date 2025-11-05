use std::fs::{self, File};
use std::io::{self, BufRead, BufReader, BufWriter, Write};
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use anyhow::{Context, Result};
use chrono::Local;
use clap::Parser;
use console::style;
use indicatif::HumanDuration;
use rayon::prelude::*;
use regex::Regex;
use serde::Serialize;
use walkdir::WalkDir;

#[derive(Parser, Debug)]
#[command(
    author,
    version,
    about = "High-performance analyzer for the disser repository."
)]
struct Args {
    /// Root directory of the dissertation repository
    #[arg(long, default_value = ".")]
    root: PathBuf,

    /// Emit JSON instead of the human friendly report
    #[arg(long)]
    json: bool,

    /// Collect and print profiling data for each analysis phase
    #[arg(long)]
    profile: bool,
}

#[derive(Default)]
struct Profiler {
    enabled: bool,
    spans: Vec<Span>,
}

#[derive(Serialize, Clone)]
struct Span {
    label: String,
    millis: f64,
}

impl Profiler {
    fn new(enabled: bool) -> Self {
        Self {
            enabled,
            spans: Vec::new(),
        }
    }

    fn run<T, F>(&mut self, label: &str, f: F) -> T
    where
        F: FnOnce() -> T,
    {
        if self.enabled {
            let start = Instant::now();
            let result = f();
            let elapsed = start.elapsed();
            self.spans.push(Span {
                label: label.to_string(),
                millis: duration_to_millis(elapsed),
            });
            result
        } else {
            f()
        }
    }
}

#[derive(Serialize)]
struct Report {
    project_root: String,
    totals: Totals,
    core_files: Vec<FileStatus>,
    chapters: Vec<ChapterReport>,
    duplicates: Vec<DuplicateStatus>,
    path_issues: Vec<PathIssue>,
    scripts: Vec<ScriptStatus>,
    ci_files: Vec<FilePresence>,
    recommendations: Vec<String>,
    diagnostic_commands: Vec<String>,
    durations: Option<Vec<Span>>,
}

#[derive(Serialize, Default)]
struct Totals {
    tex_total: usize,
    tex_root: usize,
    tex_chapters: usize,
    tex_parts: usize,
    images: usize,
    shell_scripts: usize,
}

#[derive(Serialize)]
struct FileStatus {
    name: String,
    exists: bool,
    lines: Option<usize>,
}

#[derive(Serialize)]
struct ChapterReport {
    chapter: usize,
    main: FileStatus,
    input_count: usize,
    alt_versions: Vec<String>,
    parts_count: Option<usize>,
}

#[derive(Serialize)]
struct DuplicateStatus {
    file: String,
    root_lines: Option<usize>,
    chapter_lines: Option<usize>,
    consistent: bool,
}

#[derive(Serialize)]
struct PathIssue {
    file: String,
    missing_inputs: Vec<String>,
    bad_images: Vec<String>,
}

#[derive(Serialize)]
struct ScriptStatus {
    path: String,
    exists: bool,
    executable: bool,
}

#[derive(Serialize)]
struct FilePresence {
    path: String,
    exists: bool,
}

fn main() -> Result<()> {
    let args = Args::parse();
    let root = fs::canonicalize(&args.root)
        .with_context(|| format!("Не удалось определить путь к {:?}", args.root))?;

    let mut profiler = Profiler::new(args.profile);

    let totals = profiler.run("totals", || gather_totals(&root));
    let core_files = profiler.run("core_files", || gather_core_files(&root));
    let chapters = profiler.run("chapters", || analyze_chapters(&root));
    let duplicates = profiler.run("duplicates", || check_duplicates(&root));
    let path_issues = profiler.run("path_issues", || inspect_paths(&root));
    let scripts = profiler.run("scripts", || inspect_scripts(&root));
    let ci_files = profiler.run("ci_files", || check_ci_files(&root));

    let diagnostic_commands = vec![
        "# Тест сборки основных файлов:".to_string(),
        "pdflatex -interaction=nonstopmode autoref.tex".to_string(),
        "pdflatex -interaction=nonstopmode dissertation.tex".to_string(),
        String::new(),
        "# Поиск ошибок в логах:".to_string(),
        "grep -i 'error\\|emergency' build/*.log".to_string(),
        String::new(),
        "# Статистика содержания:".to_string(),
        "texcount section*.tex".to_string(),
        String::new(),
        "# Проверка ссылок:".to_string(),
        "grep -n 'ref{' section*.tex | head -10".to_string(),
    ];

    let mut report = Report {
        project_root: root.to_string_lossy().to_string(),
        totals,
        core_files,
        chapters,
        duplicates,
        path_issues,
        scripts,
        ci_files,
        recommendations: Vec::new(),
        diagnostic_commands,
        durations: None,
    };

    if args.profile {
        report.durations = Some(profiler.spans.clone());
    }

    report.recommendations = build_recommendations(&report);

    if args.json {
        let stdout = io::stdout();
        let mut handle = stdout.lock();
        writeln!(handle, "{}", serde_json::to_string_pretty(&report)?)?;
    } else {
        print_report(&report)?;
    }

    Ok(())
}

fn gather_totals(root: &Path) -> Totals {
    let tex_total = count_ext_parallel(root, "tex");
    let tex_root = count_ext_in_dir(root, "tex");
    let tex_chapters = count_ext_in_dir(&root.join("chapters"), "tex");
    let tex_parts = count_ext_recursively(&root.join("parts"), "tex");
    let images = count_files(&root.join("images"));
    let shell_scripts = count_ext_parallel_filter(root, |ext| ext == "sh");

    Totals {
        tex_total,
        tex_root,
        tex_chapters,
        tex_parts,
        images,
        shell_scripts,
    }
}

fn count_ext_parallel(root: &Path, ext: &str) -> usize {
    WalkDir::new(root)
        .into_iter()
        .par_bridge()
        .filter_map(|entry| entry.ok())
        .filter(|entry| entry.file_type().is_file())
        .filter(|entry| {
            entry
                .path()
                .extension()
                .map_or(false, |e| e.eq_ignore_ascii_case(ext))
        })
        .count()
}

fn count_ext_parallel_filter<F>(root: &Path, predicate: F) -> usize
where
    F: Sync + Send + Fn(&str) -> bool,
{
    WalkDir::new(root)
        .into_iter()
        .par_bridge()
        .filter_map(|entry| entry.ok())
        .filter(|entry| entry.file_type().is_file())
        .filter(|entry| {
            entry
                .path()
                .extension()
                .and_then(|e| e.to_str())
                .map(|ext| predicate(ext))
                .unwrap_or(false)
        })
        .count()
}

fn count_ext_in_dir(dir: &Path, ext: &str) -> usize {
    match fs::read_dir(dir) {
        Ok(entries) => entries
            .filter_map(|entry| entry.ok())
            .filter(|entry| {
                entry
                    .path()
                    .extension()
                    .map_or(false, |e| e.eq_ignore_ascii_case(ext))
            })
            .count(),
        Err(_) => 0,
    }
}

fn count_ext_recursively(dir: &Path, ext: &str) -> usize {
    if !dir.exists() {
        return 0;
    }
    WalkDir::new(dir)
        .into_iter()
        .filter_map(|entry| entry.ok())
        .filter(|entry| entry.file_type().is_file())
        .filter(|entry| {
            entry
                .path()
                .extension()
                .map_or(false, |e| e.eq_ignore_ascii_case(ext))
        })
        .count()
}

fn count_files(dir: &Path) -> usize {
    if !dir.exists() {
        return 0;
    }
    WalkDir::new(dir)
        .into_iter()
        .filter_map(|entry| entry.ok())
        .filter(|entry| entry.file_type().is_file())
        .count()
}

fn gather_core_files(root: &Path) -> Vec<FileStatus> {
    let files = [
        "dissertation.tex",
        "dissertation_.tex",
        "autoref.tex",
        "autorefq.tex",
        "metadata.tex",
    ];

    files
        .iter()
        .map(|name| {
            let path = root.join(name);
            let (exists, lines) = file_stats(&path);
            FileStatus {
                name: name.to_string(),
                exists,
                lines,
            }
        })
        .collect()
}

fn file_stats(path: &Path) -> (bool, Option<usize>) {
    if !path.exists() {
        return (false, None);
    }
    match count_lines(path) {
        Ok(lines) => (true, Some(lines)),
        Err(_) => (true, None),
    }
}

fn count_lines(path: &Path) -> io::Result<usize> {
    let file = File::open(path)?;
    let reader = BufReader::new(file);
    Ok(reader.lines().count())
}

fn analyze_chapters(root: &Path) -> Vec<ChapterReport> {
    (1..=4)
        .map(|chapter| {
            let main_path = root.join(format!("section{chapter}.tex"));
            let (exists, lines) = file_stats(&main_path);
            let input_count = if exists {
                count_inputs(&main_path).unwrap_or(0)
            } else {
                0
            };

            let alt_versions = ["_", "q"]
                .iter()
                .map(|suffix| format!("section{chapter}{suffix}.tex"))
                .filter(|name| root.join(name).exists())
                .collect::<Vec<_>>();

            let parts_dir = root.join("parts").join(format!("section{chapter}"));
            let parts_count = if parts_dir.exists() {
                Some(count_ext_recursively(&parts_dir, "tex"))
            } else {
                None
            };

            ChapterReport {
                chapter,
                main: FileStatus {
                    name: format!("section{chapter}.tex"),
                    exists,
                    lines,
                },
                input_count,
                alt_versions,
                parts_count,
            }
        })
        .collect()
}

fn count_inputs(path: &Path) -> Result<usize> {
    let content = fs::read_to_string(path)?;
    let re = Regex::new(r"\\input\{")?;
    Ok(re.find_iter(&content).count())
}

fn check_duplicates(root: &Path) -> Vec<DuplicateStatus> {
    let mut duplicates = Vec::new();
    if let Ok(entries) = fs::read_dir(root) {
        for entry in entries.flatten() {
            let path = entry.path();
            if !path
                .extension()
                .map_or(false, |ext| ext.eq_ignore_ascii_case("tex"))
            {
                continue;
            }
            if let Some(file_name) = path.file_name().and_then(|name| name.to_str()) {
                if !file_name.starts_with("section") {
                    continue;
                }
                let chapter_path = root.join("chapters").join(file_name);
                if chapter_path.exists() {
                    let root_lines = count_lines(&path).ok();
                    let chapter_lines = count_lines(&chapter_path).ok();
                    let consistent = root_lines == chapter_lines && root_lines.is_some();
                    duplicates.push(DuplicateStatus {
                        file: file_name.to_string(),
                        root_lines,
                        chapter_lines,
                        consistent,
                    });
                }
            }
        }
    }
    duplicates.sort_by(|a, b| a.file.cmp(&b.file));
    duplicates
}

fn inspect_paths(root: &Path) -> Vec<PathIssue> {
    let files = ["dissertation.tex", "dissertation_.tex", "autoref.tex"];
    let input_re = Regex::new(r"\\input\{([^}]+)\}").unwrap();
    let include_graphics_re = Regex::new(r"\\includegraphics\{([^}]+)\}").unwrap();

    files
        .iter()
        .filter_map(|file| {
            let path = root.join(file);
            if !path.exists() {
                return None;
            }
            let content = fs::read_to_string(&path).ok()?;
            let mut missing_inputs = Vec::new();
            let mut bad_images = Vec::new();

            for caps in input_re.captures_iter(&content) {
                let candidate = caps.get(1).unwrap().as_str();
                if candidate.starts_with("section") {
                    if !root.join(candidate).exists() {
                        missing_inputs.push(candidate.to_string());
                    }
                }
            }

            for caps in include_graphics_re.captures_iter(&content) {
                let candidate = caps.get(1).unwrap().as_str();
                if !candidate.contains('/') {
                    bad_images.push(candidate.to_string());
                }
            }

            Some(PathIssue {
                file: file.to_string(),
                missing_inputs,
                bad_images,
            })
        })
        .collect()
}

fn inspect_scripts(root: &Path) -> Vec<ScriptStatus> {
    let scripts = ["scripts/build_all.sh", "scripts/autoref.sh", "scripts/d.sh"];

    scripts
        .iter()
        .map(|script| {
            let path = root.join(script);
            let exists = path.exists();
            let executable = if exists {
                match path.metadata() {
                    Ok(metadata) => metadata.permissions().mode() & 0o111 != 0,
                    Err(_) => false,
                }
            } else {
                false
            };
            ScriptStatus {
                path: script.to_string(),
                exists,
                executable,
            }
        })
        .collect()
}

fn check_ci_files(root: &Path) -> Vec<FilePresence> {
    let files = [
        ".gitlab-ci.yml",
        "bitbucket-pipelines.yml",
        ".github/workflows/latex-build.yml",
    ];

    files
        .iter()
        .map(|file| FilePresence {
            path: file.to_string(),
            exists: root.join(file).exists(),
        })
        .collect()
}

fn print_report(report: &Report) -> io::Result<()> {
    let stdout = io::stdout();
    let mut out = BufWriter::new(stdout.lock());

    writeln!(
        out,
        "{} {}",
        style("🔍 АНАЛИЗ ДИССЕРТАЦИОННОГО ПРОЕКТА").bold(),
        style(&report.project_root).dim()
    )?;
    writeln!(out, "{}", "=================================")?;
    writeln!(out)?;

    writeln!(out, "{}", style("📊 СТАТИСТИКА ПРОЕКТА").bold())?;
    writeln!(out, "=====================")?;
    writeln!(out, "  Всего .tex файлов: {}", report.totals.tex_total)?;
    writeln!(out, "  Файлы в корне: {}", report.totals.tex_root)?;
    writeln!(out, "  Файлы в chapters/: {}", report.totals.tex_chapters)?;
    writeln!(out, "  Файлы в parts/: {}", report.totals.tex_parts)?;
    writeln!(out, "  Изображения: {}", report.totals.images)?;
    writeln!(
        out,
        "  Скрипты сборки (.sh): {}",
        report.totals.shell_scripts
    )?;
    writeln!(out)?;

    writeln!(out, "{}", style("📋 ОСНОВНЫЕ ФАЙЛЫ").bold())?;
    writeln!(out, "==================")?;
    for file in &report.core_files {
        if file.exists {
            let lines = file
                .lines
                .map(|l| l.to_string())
                .unwrap_or_else(|| "—".to_string());
            writeln!(out, "  ✅ {} ({} строк)", file.name, lines)?;
        } else {
            writeln!(out, "  ❌ {} (отсутствует)", file.name)?;
        }
    }
    writeln!(out)?;

    writeln!(out, "{}", style("📚 АНАЛИЗ ГЛАВ").bold())?;
    writeln!(out, "==============")?;
    for chapter in &report.chapters {
        writeln!(out, "Глава {}:", chapter.chapter)?;
        if chapter.main.exists {
            let lines = chapter.main.lines.unwrap_or(0);
            writeln!(out, "  ✅ {} ({} строк)", chapter.main.name, lines)?;
            writeln!(
                out,
                "    └─ Подключает {} файлов через \\input",
                chapter.input_count
            )?;
        } else {
            writeln!(out, "  ❌ {} (отсутствует)", chapter.main.name)?;
        }
        if !chapter.alt_versions.is_empty() {
            writeln!(
                out,
                "    └─ Альт. версии: {}",
                chapter.alt_versions.join(", ")
            )?;
        }
        if let Some(parts) = chapter.parts_count {
            writeln!(
                out,
                "    └─ Частей в parts/{}: {}",
                chapter.main.name.trim_end_matches(".tex"),
                parts
            )?;
        }
    }
    writeln!(out)?;

    writeln!(out, "{}", style("🔄 ПРОБЛЕМЫ СИНХРОНИЗАЦИИ").bold())?;
    writeln!(out, "=========================")?;
    if report.duplicates.is_empty() {
        writeln!(out, "  Дубликаты не найдены")?;
    } else {
        for dup in &report.duplicates {
            match (dup.root_lines, dup.chapter_lines) {
                (Some(r), Some(c)) if dup.consistent => {
                    writeln!(out, "  ✅ {}: корень({}) == chapters({})", dup.file, r, c)?;
                }
                (Some(r), Some(c)) => {
                    writeln!(out, "  ⚠️  {}: корень({}) != chapters({})", dup.file, r, c)?;
                }
                _ => {
                    writeln!(out, "  ⚠️  {}: не удалось прочитать файлы", dup.file)?;
                }
            }
        }
    }
    writeln!(out)?;

    writeln!(out, "{}", style("🚨 ПРОБЛЕМЫ ПУТЕЙ").bold())?;
    writeln!(out, "=================")?;
    for issue in &report.path_issues {
        writeln!(out, "📄 {}:", issue.file)?;
        if issue.missing_inputs.is_empty() && issue.bad_images.is_empty() {
            writeln!(out, "  ✅ Пути корректны")?;
        } else {
            for missing in &issue.missing_inputs {
                writeln!(out, "  ❌ Не найден: {}", missing)?;
            }
            if !issue.bad_images.is_empty() {
                writeln!(out, "  ⚠️  Неправильные пути к изображениям:")?;
                for bad in &issue.bad_images {
                    writeln!(out, "    {}", bad)?;
                }
            }
        }
    }
    writeln!(out)?;

    writeln!(out, "{}", style("🛠️ СОСТОЯНИЕ АВТОМАТИЗАЦИИ").bold())?;
    writeln!(out, "============================")?;
    writeln!(out, "Скрипты сборки:")?;
    for script in &report.scripts {
        if !script.exists {
            writeln!(out, "  ❌ {} (отсутствует)", script.path)?;
        } else if script.executable {
            writeln!(out, "  ✅ {} (исполняемый)", script.path)?;
        } else {
            writeln!(out, "  ⚠️  {} (не исполняемый)", script.path)?;
        }
    }
    writeln!(out, "CI/CD конфигурация:")?;
    for file in &report.ci_files {
        if file.exists {
            writeln!(out, "  ✅ {}", file.path)?;
        } else {
            writeln!(out, "  ❌ {} (отсутствует)", file.path)?;
        }
    }

    writeln!(out)?;
    writeln!(out, "{}", style("📝 РЕКОМЕНДАЦИИ").bold())?;
    writeln!(out, "===============")?;
    if report.recommendations.is_empty() {
        writeln!(out, "✅ Критических проблем не обнаружено!")?;
    } else {
        writeln!(out, "Приоритетные задачи:")?;
        for rec in &report.recommendations {
            writeln!(out, "  {}", rec)?;
        }
    }

    writeln!(out)?;
    writeln!(
        out,
        "{}",
        style("📊 КОМАНДЫ ДЛЯ БЫСТРОЙ ДИАГНОСТИКИ").bold()
    )?;
    writeln!(out, "====================================")?;
    for command in &report.diagnostic_commands {
        writeln!(out, "{}", command)?;
    }

    if let Some(spans) = &report.durations {
        writeln!(out)?;
        writeln!(out, "{}", style("⏱️ ПРОФИЛИРОВАНИЕ").bold())?;
        writeln!(out, "=================")?;
        for span in spans {
            writeln!(
                out,
                "  {:<20} {}",
                span.label,
                HumanDuration(Duration::from_secs_f64(span.millis / 1000.0))
            )?;
        }
    }

    writeln!(out)?;
    writeln!(
        out,
        "✅ Анализ завершен: {}",
        Local::now().format("%Y-%m-%d %H:%M:%S")
    )?;
    writeln!(
        out,
        "📋 Следующий шаг: создать GitHub Issues на основе найденных проблем"
    )?;

    out.flush()?;
    Ok(())
}

fn duration_to_millis(duration: Duration) -> f64 {
    (duration.as_secs() as f64 * 1000.0) + (duration.subsec_nanos() as f64 / 1_000_000.0)
}

fn build_recommendations(report: &Report) -> Vec<String> {
    let mut recs = Vec::new();

    if report.duplicates.iter().any(|dup| !dup.consistent) {
        recs.push(
            "🔄 Завершить миграцию структуры — устранить расхождения между корнем и chapters/"
                .to_string(),
        );
    }

    if report
        .path_issues
        .iter()
        .any(|issue| !issue.bad_images.is_empty())
    {
        recs.push("🖼️ Исправить пути к изображениям в основных документах".to_string());
    }

    if report
        .path_issues
        .iter()
        .any(|issue| !issue.missing_inputs.is_empty())
    {
        recs.push("📂 Добавить отсутствующие файлы разделов, указанные в \\input".to_string());
    }

    if report
        .scripts
        .iter()
        .any(|script| script.exists && !script.executable)
    {
        recs.push("⚙️ Сделать скрипты исполняемыми: chmod +x scripts/*.sh".to_string());
    }

    recs
}
