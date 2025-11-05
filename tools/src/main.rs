use clap::Parser;
use indicatif::{ProgressBar, ProgressStyle};
use rayon::prelude::*;
use std::cmp::Reverse;
use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::io::{self, BufRead, BufReader, IsTerminal};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use walkdir::{DirEntry, WalkDir};

const TEXT_EXTENSIONS: &[&str] = &[
    "tex", "sty", "cls", "md", "txt", "sh", "cmd", "rs", "py", "yml", "yaml",
];

#[derive(Parser, Debug)]
#[command(
    name = "disser-profiler",
    version,
    about = "Профилирует дерево репозитория и ищет наиболее тяжелые файлы"
)]
struct Cli {
    /// Корневая папка для анализа
    #[arg(value_name = "PATH", default_value = ".")]
    path: PathBuf,

    /// Количество горячих точек, выводимых в отчёте
    #[arg(short, long, default_value_t = 10)]
    top: usize,

    /// Не подсчитывать количество строк в текстовых файлах
    #[arg(long)]
    no_lines: bool,

    /// Включать скрытые файлы и директории (начинающиеся с .)
    #[arg(long)]
    hidden: bool,
}

#[derive(Clone, Debug)]
struct Config {
    root: PathBuf,
    top: usize,
    count_lines: bool,
    include_hidden: bool,
}

impl TryFrom<Cli> for Config {
    type Error = String;

    fn try_from(cli: Cli) -> Result<Self, Self::Error> {
        let path = if cli.path == Path::new(".") {
            std::env::current_dir()
                .map_err(|err| format!("Не удалось получить текущую директорию: {err}"))?
        } else {
            cli.path
        };

        if !path.exists() {
            return Err(format!("Путь {} не существует", path.display()));
        }
        if !path.is_dir() {
            return Err(format!("Путь {} не является директорией", path.display()));
        }

        let root = path
            .canonicalize()
            .map_err(|err| format!("Не удалось канонизировать путь {}: {err}", path.display()))?;

        Ok(Self {
            root,
            top: cli.top.max(1),
            count_lines: !cli.no_lines,
            include_hidden: cli.hidden,
        })
    }
}

#[derive(Default, Debug)]
struct ExtensionStats {
    files: usize,
    bytes: u64,
    line_files: usize,
    lines: u64,
}

#[derive(Default, Debug)]
struct DirectoryStats {
    files: usize,
    bytes: u64,
    line_files: usize,
    lines: u64,
}

#[derive(Debug)]
struct FileReport {
    path: PathBuf,
    extension: Option<String>,
    bytes: u64,
    lines: Option<u64>,
}

fn main() {
    let cli = Cli::parse();
    let config = match Config::try_from(cli) {
        Ok(cfg) => cfg,
        Err(err) => {
            eprintln!("Ошибка конфигурации: {err}");
            std::process::exit(2);
        }
    };

    if let Err(err) = run(config) {
        eprintln!("Ошибка выполнения профайлера: {err}");
        std::process::exit(1);
    }
}

fn run(config: Config) -> Result<(), Box<dyn std::error::Error>> {
    let start = Instant::now();
    let mut dir_count = 0usize;
    let mut file_paths = Vec::new();
    let mut walker_warnings = Vec::new();

    let include_hidden = config.include_hidden;
    let walker = WalkDir::new(&config.root)
        .follow_links(false)
        .into_iter()
        .filter_entry(move |entry| include_hidden || !is_hidden(entry));

    for entry in walker {
        match entry {
            Ok(entry) => {
                if entry.file_type().is_dir() {
                    dir_count += 1;
                } else if entry.file_type().is_file() {
                    file_paths.push(entry.into_path());
                }
            }
            Err(err) => walker_warnings.push(format!("Ошибка обхода: {err}")),
        }
    }

    let total_candidates = file_paths.len();
    let progress = create_progress_bar(total_candidates);
    let processed = Arc::new(AtomicUsize::new(0));
    let warnings = Arc::new(Mutex::new(Vec::new()));
    let count_lines = config.count_lines;

    let reports: Vec<FileReport> = file_paths
        .into_par_iter()
        .filter_map(|path| {
            let progress_clone = progress.clone();
            let processed_clone = processed.clone();
            let warnings_clone = warnings.clone();
            let result = analyze_path(path, count_lines);

            if let Some(pb) = &progress_clone {
                let current = processed_clone.fetch_add(1, Ordering::Relaxed) + 1;
                if current % 75 == 0 {
                    pb.set_message(format!(
                        "Профилирование файлов... {current}/{total_candidates}"
                    ));
                }
            }

            match result {
                Ok(report) => Some(report),
                Err(err) => {
                    if let Ok(mut guard) = warnings_clone.lock() {
                        guard.push(err);
                    }
                    None
                }
            }
        })
        .collect();

    if let Some(pb) = &progress {
        pb.finish_with_message("Профилирование завершено");
    }

    let elapsed = start.elapsed();
    let mut extension_stats: BTreeMap<String, ExtensionStats> = BTreeMap::new();
    let mut directory_stats: HashMap<String, DirectoryStats> = HashMap::new();

    for report in &reports {
        let key = report
            .extension
            .clone()
            .unwrap_or_else(|| "<без расширения>".to_string());
        let entry = extension_stats.entry(key).or_default();
        entry.files += 1;
        entry.bytes += report.bytes;
        if let Some(lines) = report.lines {
            entry.line_files += 1;
            entry.lines += lines;
        }

        let parent = report
            .path
            .parent()
            .map(|p| display_path(&config.root, p))
            .unwrap_or_else(|| String::from("."));
        let dir_entry = directory_stats.entry(parent).or_default();
        dir_entry.files += 1;
        dir_entry.bytes += report.bytes;
        if let Some(lines) = report.lines {
            dir_entry.line_files += 1;
            dir_entry.lines += lines;
        }
    }

    let total_files = reports.len();
    let total_bytes: u64 = reports.iter().map(|r| r.bytes).sum();
    let total_lines: u64 = reports.iter().filter_map(|r| r.lines).sum();

    print_summary(
        &config,
        dir_count,
        total_files,
        total_bytes,
        total_lines,
        elapsed,
    );
    print_extension_table(&config, &extension_stats);
    print_top_files_by_size(&config, &reports);
    if config.count_lines {
        print_top_files_by_lines(&config, &reports);
    }
    print_hot_directories(&config, directory_stats);

    let mut all_warnings = walker_warnings;
    if let Ok(guard) = warnings.lock() {
        all_warnings.extend(guard.iter().cloned());
    }
    if !all_warnings.is_empty() {
        println!("\n⚠️  Предупреждения ({}):", all_warnings.len());
        for warning in all_warnings.iter().take(10) {
            println!("  - {warning}");
        }
        if all_warnings.len() > 10 {
            println!("  ... и ещё {} предупреждений", all_warnings.len() - 10);
        }
    }

    Ok(())
}

fn analyze_path(path: PathBuf, count_lines: bool) -> Result<FileReport, String> {
    let metadata = fs::metadata(&path)
        .map_err(|err| format!("{}: не удалось получить метаданные ({err})", path.display()))?;
    let bytes = metadata.len();
    let extension = path
        .extension()
        .and_then(|os| os.to_str())
        .map(|s| s.to_ascii_lowercase());

    let lines = if count_lines && extension.as_deref().map_or(false, is_text_extension) {
        match count_lines_in_file(&path) {
            Ok(lines) => Some(lines),
            Err(err) => return Err(format!("{}: ошибка подсчёта строк ({err})", path.display())),
        }
    } else {
        None
    };

    Ok(FileReport {
        path,
        extension,
        bytes,
        lines,
    })
}

fn count_lines_in_file(path: &Path) -> io::Result<u64> {
    let file = fs::File::open(path)?;
    let mut reader = BufReader::new(file);
    let mut count = 0u64;
    let mut buffer = Vec::with_capacity(8 * 1024);

    loop {
        let bytes_read = reader.read_until(b'\n', &mut buffer)?;
        if bytes_read == 0 {
            break;
        }
        count += 1;
        buffer.clear();
    }

    Ok(count)
}

fn print_summary(
    config: &Config,
    dir_count: usize,
    total_files: usize,
    total_bytes: u64,
    total_lines: u64,
    elapsed: Duration,
) {
    println!("\n🚀 DISser Profiler");
    println!("Корневая директория: {}", config.root.display());
    println!("Учитывать скрытые файлы: {}", yes_no(config.include_hidden));
    println!("Подсчёт строк: {}", yes_no(config.count_lines));
    println!(
        "Просканированных директорий: {}",
        format_number(dir_count as u64)
    );
    println!(
        "Проанализированных файлов: {}",
        format_number(total_files as u64)
    );
    println!("Совокупный размер: {}", format_bytes(total_bytes));
    if config.count_lines {
        println!("Суммарное число строк: {}", format_number(total_lines));
    }
    println!("Время выполнения: {}", format_duration(elapsed));
}

fn print_extension_table(config: &Config, stats: &BTreeMap<String, ExtensionStats>) {
    if stats.is_empty() {
        println!("\nДанные по расширениям отсутствуют.");
        return;
    }

    if config.count_lines {
        println!("\nСводка по расширениям:");
        println!(
            "{:<16} {:>10} {:>14} {:>14} {:>14} {:>14}",
            "Расширение", "Файлы", "Общий размер", "Средний размер", "Строки", "Строк/файл"
        );
    } else {
        println!("\nСводка по расширениям (без подсчёта строк):");
        println!(
            "{:<16} {:>10} {:>14} {:>14}",
            "Расширение", "Файлы", "Общий размер", "Средний размер"
        );
    }

    for (ext, entry) in stats {
        if config.count_lines {
            let avg_lines = if entry.line_files > 0 {
                Some(entry.lines / entry.line_files as u64)
            } else {
                None
            };
            println!(
                "{:<16} {:>10} {:>14} {:>14} {:>14} {:>14}",
                ext,
                format_number(entry.files as u64),
                format_bytes(entry.bytes),
                format_bytes(entry.bytes / entry.files.max(1) as u64),
                if entry.line_files > 0 {
                    format_number(entry.lines)
                } else {
                    "-".to_string()
                },
                avg_lines
                    .map(format_number)
                    .unwrap_or_else(|| "-".to_string())
            );
        } else {
            println!(
                "{:<16} {:>10} {:>14} {:>14}",
                ext,
                format_number(entry.files as u64),
                format_bytes(entry.bytes),
                format_bytes(entry.bytes / entry.files.max(1) as u64)
            );
        }
    }
}

fn print_top_files_by_size(config: &Config, reports: &[FileReport]) {
    if reports.is_empty() {
        return;
    }
    let mut sorted: Vec<&FileReport> = reports.iter().collect();
    sorted.sort_by_key(|report| Reverse(report.bytes));
    sorted.truncate(config.top.min(sorted.len()));

    println!("\nТоп-{} файлов по размеру:", sorted.len());
    println!("{:>4} {:>12}  {}", "№", "Размер", "Путь");
    for (idx, report) in sorted.iter().enumerate() {
        println!(
            "{:>4} {:>12}  {}",
            idx + 1,
            format_bytes(report.bytes),
            display_path(&config.root, &report.path)
        );
    }
}

fn print_top_files_by_lines(config: &Config, reports: &[FileReport]) {
    let mut sorted: Vec<&FileReport> = reports
        .iter()
        .filter(|report| report.lines.is_some())
        .collect();
    if sorted.is_empty() {
        return;
    }
    sorted.sort_by_key(|report| Reverse(report.lines.unwrap()));
    sorted.truncate(config.top.min(sorted.len()));

    println!("\nТоп-{} текстовых файлов по строкам:", sorted.len());
    println!("{:>4} {:>12}  {}", "№", "Строк", "Путь");
    for (idx, report) in sorted.iter().enumerate() {
        println!(
            "{:>4} {:>12}  {}",
            idx + 1,
            format_number(report.lines.unwrap()),
            display_path(&config.root, &report.path)
        );
    }
}

fn print_hot_directories(config: &Config, stats: HashMap<String, DirectoryStats>) {
    if stats.is_empty() {
        return;
    }

    let mut entries: Vec<(String, DirectoryStats)> = stats.into_iter().collect();
    entries.sort_by_key(|(_, stat)| Reverse(stat.bytes));
    entries.truncate(config.top.min(entries.len()));

    println!("\nНаиболее тяжёлые директории:");
    if config.count_lines {
        println!("{:>4} {:>12} {:>12}  {}", "№", "Размер", "Строк", "Путь");
    } else {
        println!("{:>4} {:>12}  {}", "№", "Размер", "Путь");
    }

    for (idx, (dir, stat)) in entries.iter().enumerate() {
        if config.count_lines {
            println!(
                "{:>4} {:>12} {:>12}  {}",
                idx + 1,
                format_bytes(stat.bytes),
                if stat.line_files > 0 {
                    format_number(stat.lines)
                } else {
                    "-".to_string()
                },
                dir
            );
        } else {
            println!("{:>4} {:>12}  {}", idx + 1, format_bytes(stat.bytes), dir);
        }
    }
}

fn create_progress_bar(total: usize) -> Option<ProgressBar> {
    if total < 200 {
        return None;
    }
    if !io::stderr().is_terminal() {
        return None;
    }

    let pb = ProgressBar::new_spinner();
    let style = ProgressStyle::with_template("{spinner:.green} {msg}").unwrap();
    pb.set_style(style);
    pb.set_message(format!("Профилирование файлов... 0/{total}"));
    pb.enable_steady_tick(Duration::from_millis(120));
    Some(pb)
}

fn yes_no(value: bool) -> &'static str {
    if value {
        "да"
    } else {
        "нет"
    }
}

fn format_number(value: u64) -> String {
    let s = value.to_string();
    let mut chunks = Vec::new();
    let mut current = String::new();
    for (idx, ch) in s.chars().rev().enumerate() {
        if idx > 0 && idx % 3 == 0 {
            chunks.push(current.clone());
            current.clear();
        }
        current.insert(0, ch);
    }
    chunks.push(current);
    chunks.reverse();
    chunks.join(" ")
}

fn format_bytes(bytes: u64) -> String {
    const UNITS: [&str; 5] = ["Б", "КБ", "МБ", "ГБ", "ТБ"];
    let mut value = bytes as f64;
    let mut unit = 0usize;
    while value >= 1024.0 && unit < UNITS.len() - 1 {
        value /= 1024.0;
        unit += 1;
    }
    if unit == 0 {
        format!("{} {}", bytes, UNITS[unit])
    } else {
        format!("{:.2} {}", value, UNITS[unit])
    }
}

fn format_duration(duration: Duration) -> String {
    let secs = duration.as_secs();
    let millis = duration.subsec_millis();
    if secs == 0 {
        format!("{} мс", millis)
    } else {
        let minutes = secs / 60;
        let seconds = secs % 60;
        if minutes > 0 {
            format!("{} мин {}.{:03} с", minutes, seconds, millis)
        } else {
            format!("{}.{:03} с", seconds, millis)
        }
    }
}

fn display_path(root: &Path, path: &Path) -> String {
    path.strip_prefix(root)
        .map(|rel| {
            if rel.as_os_str().is_empty() {
                String::from(".")
            } else {
                rel.to_string_lossy().replace("\\", "/")
            }
        })
        .unwrap_or_else(|_| path.to_string_lossy().to_string())
}

fn is_hidden(entry: &DirEntry) -> bool {
    entry
        .file_name()
        .to_str()
        .map(|name| name.starts_with('.'))
        .unwrap_or(false)
}

fn is_text_extension(ext: &str) -> bool {
    TEXT_EXTENSIONS
        .iter()
        .any(|candidate| candidate.eq_ignore_ascii_case(ext))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn format_number_groups_digits() {
        assert_eq!(format_number(0), "0");
        assert_eq!(format_number(12), "12");
        assert_eq!(format_number(1234), "1 234");
        assert_eq!(format_number(1234567), "1 234 567");
    }

    #[test]
    fn format_bytes_converts_units() {
        assert_eq!(format_bytes(512), "512 Б");
        assert_eq!(format_bytes(1024), "1.00 КБ");
        assert_eq!(format_bytes(1024 * 1024), "1.00 МБ");
    }

    #[test]
    fn display_path_relativizes() {
        let root = PathBuf::from("/tmp/repo");
        let file = root.join("section1.tex");
        assert_eq!(display_path(&root, &file), "section1.tex");

        let nested = root.join("parts/section1/01-title.tex");
        assert_eq!(display_path(&root, &nested), "parts/section1/01-title.tex");
    }

    #[test]
    fn detects_text_extension() {
        assert!(is_text_extension("tex"));
        assert!(is_text_extension("TeX"));
        assert!(!is_text_extension("png"));
    }
}
