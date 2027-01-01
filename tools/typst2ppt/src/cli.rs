use std::path::PathBuf;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ImageFormat {
    Auto,
    Png,
    Jpeg,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CliArgs {
    pub input: PathBuf,
    pub output: PathBuf,
    pub root: PathBuf,
    pub pdf: Option<PathBuf>,
    pub odp: Option<PathBuf>,
    pub slides_dir: Option<PathBuf>,
    pub ppi: u16,
    pub image_format: ImageFormat,
    pub jpeg_quality: u8,
    pub expected_slides: Option<usize>,
    pub manifest: Option<PathBuf>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum CliAction {
    Help,
    Run(CliArgs),
}

pub fn help_text() -> &'static str {
    "\
typst2ppt — компилятор презентаций Typst (.typ) в Microsoft PowerPoint (.ppt)

Использование:
  typst2ppt <INPUT.typ> -o <OUTPUT.ppt> [опции]

Опции:
  -o, --output <PATH>           Выходной файл PowerPoint (.ppt) [обязательно]
      --root <DIR>              Корневой каталог Typst (по умолчанию '.')
      --pdf <PATH>              Дополнительно собрать векторный PDF через typst
      --odp <PATH>              Дополнительно сохранить промежуточный ODP
      --slides-dir <DIR>        Сохранить отрендеренные PNG-слайды (slide-01.png ...)
      --ppi <N>                 Разрешение рендеринга слайдов PNG (по умолчанию 120)
      --image-format <FMT>      Формат слайдов в PPT: auto | png | jpeg (по умолчанию auto)
      --jpeg-quality <1..100>   Качество JPEG при упаковке (по умолчанию 88)
      --expected-slides <N>     Проверить точное количество слайдов
      --manifest <PATH>         Сохранить JSON-манифест сборки
  -h, --help                    Показать эту справку
"
}

fn next_val<I: Iterator<Item = String>>(iter: &mut I, flag: &str) -> Result<String, String> {
    iter.next()
        .ok_or_else(|| format!("Отсутствует значение для флага {flag}"))
}

pub fn parse_args<I>(args: I) -> Result<CliAction, String>
where
    I: IntoIterator<Item = String>,
{
    let mut iter = args.into_iter();
    let _program = iter.next();

    let mut input: Option<PathBuf> = None;
    let mut output: Option<PathBuf> = None;
    let mut root: Option<PathBuf> = None;
    let mut pdf: Option<PathBuf> = None;
    let mut odp: Option<PathBuf> = None;
    let mut slides_dir: Option<PathBuf> = None;
    let mut ppi: u16 = 120;
    let mut image_format = ImageFormat::Auto;
    let mut jpeg_quality: u8 = 88;
    let mut expected_slides: Option<usize> = None;
    let mut manifest: Option<PathBuf> = None;

    while let Some(arg) = iter.next() {
        match arg.as_str() {
            "-h" | "--help" => return Ok(CliAction::Help),
            "-o" | "--output" => {
                output = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            "--root" => {
                root = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            "--pdf" => {
                pdf = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            "--odp" => {
                odp = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            "--slides-dir" => {
                slides_dir = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            "--ppi" => {
                let raw = next_val(&mut iter, &arg)?;
                let parsed: u16 = raw
                    .parse()
                    .map_err(|_| format!("Некорректное значение --ppi: {raw}"))?;
                if parsed == 0 {
                    return Err("--ppi должен быть больше 0".to_string());
                }
                ppi = parsed;
            }
            "--image-format" => {
                let raw = next_val(&mut iter, &arg)?;
                image_format = match raw.as_str() {
                    "auto" => ImageFormat::Auto,
                    "png" => ImageFormat::Png,
                    "jpeg" | "jpg" => ImageFormat::Jpeg,
                    _ => return Err(format!("Неизвестный формат --image-format: {raw}")),
                };
            }
            "--jpeg-quality" => {
                let raw = next_val(&mut iter, &arg)?;
                let parsed: u8 = raw
                    .parse()
                    .map_err(|_| format!("Некорректное значение --jpeg-quality: {raw}"))?;
                if !(1..=100).contains(&parsed) {
                    return Err("--jpeg-quality должен быть в диапазоне 1..100".to_string());
                }
                jpeg_quality = parsed;
            }
            "--expected-slides" => {
                let raw = next_val(&mut iter, &arg)?;
                let parsed: usize = raw
                    .parse()
                    .map_err(|_| format!("Некорректное значение --expected-slides: {raw}"))?;
                if parsed == 0 {
                    return Err("--expected-slides должен быть больше 0".to_string());
                }
                expected_slides = Some(parsed);
            }
            "--manifest" => {
                manifest = Some(PathBuf::from(next_val(&mut iter, &arg)?));
            }
            other if other.starts_with('-') => {
                return Err(format!("Неизвестный аргумент: {other}"));
            }
            pos => {
                if input.is_some() {
                    return Err(format!("Лишний позиционный аргумент: {pos}"));
                }
                input = Some(PathBuf::from(pos));
            }
        }
    }

    let input_path = input.ok_or_else(|| "Не указан входной файл <INPUT.typ>".to_string())?;
    let output_path =
        output.ok_or_else(|| "Не указан выходной файл -o <OUTPUT.ppt>".to_string())?;
    let root_path = root.unwrap_or_else(|| PathBuf::from("."));

    Ok(CliAction::Run(CliArgs {
        input: input_path,
        output: output_path,
        root: root_path,
        pdf,
        odp,
        slides_dir,
        ppi,
        image_format,
        jpeg_quality,
        expected_slides,
        manifest,
    }))
}
