pub mod cli;
pub mod ir;
pub mod json_eval;
pub mod odp;
pub mod png;
pub mod ppt;
pub mod zip_writer;

use std::fmt::Write as _;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use cli::{CliArgs, ImageFormat};
use ir::{build_ir, PresentationIr};
use json_eval::{json_escape, query_slide_metadata};
use odp::build_odp;
use ppt::{convert_odp_to_ppt, write_atomic, TempDirGuard};

#[derive(Debug, Clone)]
pub struct CompileReport {
    pub slides: usize,
    pub width_cm: f64,
    pub height_cm: f64,
    pub ppi: u16,
    pub odp_bytes: usize,
    pub ppt_bytes: usize,
}

fn extract_slide_number(path: &Path) -> Option<usize> {
    let stem = path.file_stem()?.to_str()?;
    let suffix = stem.strip_prefix("slide-")?;
    suffix.parse::<usize>().ok()
}

fn render_typst_pngs(input: &Path, root: &Path, ppi: u16) -> Result<Vec<Vec<u8>>, String> {
    let tmp = TempDirGuard::new("typst2ppt-png")?;
    let pattern = tmp.path.join("slide-{0p}.png");
    let ppi_str = ppi.to_string();

    let output = Command::new("typst")
        .arg("compile")
        .arg("--format")
        .arg("png")
        .arg("--ppi")
        .arg(&ppi_str)
        .arg("--root")
        .arg(root)
        .arg(input)
        .arg(&pattern)
        .output()
        .map_err(|e| format!("Не удалось запустить typst compile: {e}"))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        return Err(format!("Ошибка typst compile (PNG): {stderr}"));
    }

    let mut entries: Vec<(usize, PathBuf)> = Vec::new();
    for entry in fs::read_dir(&tmp.path).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let path = entry.path();
        if path.extension().and_then(|e| e.to_str()) == Some("png") {
            if let Some(num) = extract_slide_number(&path) {
                entries.push((num, path));
            }
        }
    }
    entries.sort_by_key(|(num, _)| *num);

    let mut pages = Vec::with_capacity(entries.len());
    for (_, path) in entries {
        pages.push(fs::read(&path).map_err(|e| format!("Ошибка чтения {}: {e}", path.display()))?);
    }
    Ok(pages)
}

fn render_typst_pdf(input: &Path, root: &Path, out_pdf: &Path) -> Result<(), String> {
    let tmp = TempDirGuard::new("typst2ppt-pdf")?;
    let pdf_tmp = tmp.path.join("out.pdf");

    let output = Command::new("typst")
        .arg("compile")
        .arg("--format")
        .arg("pdf")
        .arg("--root")
        .arg(root)
        .arg(input)
        .arg(&pdf_tmp)
        .output()
        .map_err(|e| format!("Не удалось запустить typst compile (PDF): {e}"))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        return Err(format!("Ошибка typst compile (PDF): {stderr}"));
    }

    let bytes = fs::read(&pdf_tmp).map_err(|e| format!("Ошибка чтения PDF: {e}"))?;
    write_atomic(out_pdf, &bytes)
}

fn write_slides_dir(slides_dir: &Path, ir: &PresentationIr) -> Result<(), String> {
    fs::create_dir_all(slides_dir)
        .map_err(|e| format!("Не удалось создать каталог {}: {e}", slides_dir.display()))?;
    for entry in fs::read_dir(slides_dir).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let path = entry.path();
        if let Some(name) = path.file_name().and_then(|n| n.to_str()) {
            if name.starts_with("slide-") && name.ends_with(".png") {
                let _ = fs::remove_file(path);
            }
        }
    }
    for slide in &ir.slides {
        let dest = slides_dir.join(format!("slide-{:02}.png", slide.number));
        write_atomic(&dest, &slide.png_bytes)?;
    }
    Ok(())
}

fn render_manifest_json(args: &CliArgs, ir: &PresentationIr, report: &CompileReport) -> String {
    let mut slides_json = String::new();
    for (idx, s) in ir.slides.iter().enumerate() {
        let comma = if idx + 1 < ir.slides.len() { "," } else { "" };
        let legacy = s
            .legacy_assets
            .iter()
            .map(|a| json_escape(a))
            .collect::<Vec<_>>()
            .join(", ");
        let generated = s
            .generated_assets
            .iter()
            .map(|a| json_escape(a))
            .collect::<Vec<_>>()
            .join(", ");
        let _ = writeln!(
            slides_json,
            "    {{\"number\": {}, \"part\": {}, \"title\": {}, \"width_px\": {}, \"height_px\": {}, \"png_bytes\": {}, \"legacy_assets\": [{}], \"generated_assets\": [{}]}}{}",
            s.number,
            json_escape(&s.part),
            json_escape(&s.title),
            s.width_px,
            s.height_px,
            s.png_bytes.len(),
            legacy,
            generated,
            comma
        );
    }
    format!(
        "{{\n  \"input\": {},\n  \"output\": {},\n  \"slides\": {},\n  \"width_cm\": {:.3},\n  \"height_cm\": {:.3},\n  \"ppi\": {},\n  \"odp_bytes\": {},\n  \"ppt_bytes\": {},\n  \"slide_items\": [\n{}  ]\n}}\n",
        json_escape(&args.input.display().to_string()),
        json_escape(&args.output.display().to_string()),
        report.slides,
        report.width_cm,
        report.height_cm,
        report.ppi,
        report.odp_bytes,
        report.ppt_bytes,
        slides_json
    )
}

fn convert_png_to_jpeg(png_bytes: &[u8], quality: u8) -> Result<Vec<u8>, String> {
    let tmp = TempDirGuard::new("typst2ppt-jpg")?;
    let in_png = tmp.path.join("slide.png");
    let out_jpg = tmp.path.join("slide.jpg");
    fs::write(&in_png, png_bytes).map_err(|e| format!("Ошибка записи PNG: {e}"))?;

    let q_str = quality.to_string();
    let output = Command::new("convert")
        .arg(&in_png)
        .arg("-quality")
        .arg(&q_str)
        .arg(&out_jpg)
        .output()
        .map_err(|e| format!("Не удалось запустить ImageMagick convert: {e}"))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        return Err(format!("Ошибка convert в JPEG: {stderr}"));
    }
    fs::read(&out_jpg).map_err(|e| format!("Ошибка чтения JPEG: {e}"))
}

fn apply_image_compression(
    ir: &mut PresentationIr,
    format: ImageFormat,
    jpeg_quality: u8,
) -> Result<(), String> {
    let use_jpeg = match format {
        ImageFormat::Png => false,
        ImageFormat::Jpeg => true,
        ImageFormat::Auto => Command::new("convert")
            .arg("-version")
            .output()
            .map(|o| o.status.success())
            .unwrap_or(false),
    };
    if !use_jpeg {
        return Ok(());
    }
    for slide in &mut ir.slides {
        slide.embed_bytes = convert_png_to_jpeg(&slide.png_bytes, jpeg_quality)?;
        slide.embed_ext = "jpg";
        slide.embed_mime = "image/jpeg";
    }
    Ok(())
}

pub fn compile_typst_to_ppt(args: &CliArgs) -> Result<CompileReport, String> {
    if !args.input.is_file() {
        return Err(format!("Входной файл не найден: {}", args.input.display()));
    }
    let metadata = query_slide_metadata(&args.input, &args.root)?;
    let pngs = render_typst_pngs(&args.input, &args.root, args.ppi)?;
    let ir = build_ir(pngs, metadata, args.ppi, args.expected_slides)?;

    if let Some(ref slides_dir) = args.slides_dir {
        write_slides_dir(slides_dir, &ir)?;
    }
    if let Some(ref pdf_out) = args.pdf {
        render_typst_pdf(&args.input, &args.root, pdf_out)?;
    }

    let mut ir = ir;
    apply_image_compression(&mut ir, args.image_format, args.jpeg_quality)?;

    let odp_bytes = build_odp(&ir)?;
    if let Some(ref odp_out) = args.odp {
        write_atomic(odp_out, &odp_bytes)?;
    }

    let ppt_bytes_len = convert_odp_to_ppt(&odp_bytes, &args.output)?;
    let report = CompileReport {
        slides: ir.slides.len(),
        width_cm: ir.width_cm,
        height_cm: ir.height_cm,
        ppi: args.ppi,
        odp_bytes: odp_bytes.len(),
        ppt_bytes: ppt_bytes_len,
    };

    if let Some(ref manifest_path) = args.manifest {
        let json = render_manifest_json(args, &ir, &report);
        write_atomic(manifest_path, json.as_bytes())?;
    }

    Ok(report)
}
