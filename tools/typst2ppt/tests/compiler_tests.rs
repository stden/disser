use std::fs;
use std::path::PathBuf;

use typst2ppt::cli::{parse_args, CliAction, ImageFormat};
use typst2ppt::compile_typst_to_ppt;
use typst2ppt::ir::build_ir;
use typst2ppt::json_eval::{json_escape, parse_json, parse_slide_metadata, SlideMeta};
use typst2ppt::odp::{build_odp, xml_escape};
use typst2ppt::png::read_png_dimensions;
use typst2ppt::ppt::{verify_ms_cfb_magic, TempDirGuard, MS_CFB_MAGIC};
use typst2ppt::zip_writer::{crc32, ZipBuilder};

fn fake_png(width: u32, height: u32) -> Vec<u8> {
    let mut out = Vec::with_capacity(32);
    out.extend_from_slice(&[0x89, b'P', b'N', b'G', 0x0D, 0x0A, 0x1A, 0x0A]);
    out.extend_from_slice(&13u32.to_be_bytes());
    out.extend_from_slice(b"IHDR");
    out.extend_from_slice(&width.to_be_bytes());
    out.extend_from_slice(&height.to_be_bytes());
    out.extend_from_slice(&[8, 6, 0, 0, 0, 0, 0, 0, 0]);
    out
}

#[test]
fn cli_parsing_supports_all_flags_and_rejects_invalid() {
    let help = parse_args(["typst2ppt".to_string(), "--help".to_string()]).unwrap();
    assert_eq!(help, CliAction::Help);

    let parsed = parse_args([
        "typst2ppt".into(),
        "presentation/poya/poya.typ".into(),
        "-o".into(),
        "ПОЯ.ppt".into(),
        "--root".into(),
        ".".into(),
        "--pdf".into(),
        "build/ПОЯ.pdf".into(),
        "--odp".into(),
        "build/ПОЯ.odp".into(),
        "--slides-dir".into(),
        "build/ppt_slides".into(),
        "--ppi".into(),
        "120".into(),
        "--image-format".into(),
        "jpeg".into(),
        "--jpeg-quality".into(),
        "85".into(),
        "--expected-slides".into(),
        "55".into(),
        "--manifest".into(),
        "build/manifest.json".into(),
    ])
    .unwrap();

    let CliAction::Run(args) = parsed else {
        panic!("ожидался CliAction::Run");
    };
    assert_eq!(args.input, PathBuf::from("presentation/poya/poya.typ"));
    assert_eq!(args.output, PathBuf::from("ПОЯ.ppt"));
    assert_eq!(args.ppi, 120);
    assert_eq!(args.image_format, ImageFormat::Jpeg);
    assert_eq!(args.jpeg_quality, 85);
    assert_eq!(args.expected_slides, Some(55));
    assert!(args.pdf.is_some());
    assert!(args.odp.is_some());
    assert!(args.slides_dir.is_some());
    assert!(args.manifest.is_some());

    assert!(parse_args(["typst2ppt".into()]).is_err());
    assert!(parse_args(["typst2ppt".into(), "in.typ".into()]).is_err());
    assert!(parse_args(["typst2ppt".into(), "--ppi".into(), "0".into()]).is_err());
    assert!(parse_args(["typst2ppt".into(), "--image-format".into(), "bmp".into()]).is_err());
    assert!(parse_args(["typst2ppt".into(), "--jpeg-quality".into(), "101".into()]).is_err());
    assert!(parse_args(["typst2ppt".into(), "--unknown".into()]).is_err());
    assert!(parse_args([
        "typst2ppt".into(),
        "a.typ".into(),
        "b.typ".into(),
        "-o".into(),
        "c.ppt".into()
    ])
    .is_err());
}

#[test]
fn json_parser_handles_cyrillic_escapes_and_slide_metadata() {
    let raw = r#"[
      {
        "number": 1,
        "part": "Введение",
        "title": "Предметно-\"ориентированное\" \\ программирование \u0410",
        "text": ["Строка 1", "Строка 2"],
        "legacy_assets": ["media/legacy/slide-03-01.jpg"],
        "generated_assets": ["media/generated/gen-01-dsl-overview.svg"]
      }
    ]"#;
    let parsed = parse_slide_metadata(raw).unwrap();
    assert_eq!(parsed.len(), 1);
    assert_eq!(parsed[0].number, 1);
    assert_eq!(parsed[0].part, "Введение");
    assert!(parsed[0]
        .title
        .contains("\"ориентированное\" \\ программирование А"));
    assert_eq!(parsed[0].text, vec!["Строка 1", "Строка 2"]);
    assert_eq!(
        parsed[0].legacy_assets,
        vec!["media/legacy/slide-03-01.jpg"]
    );
    assert_eq!(
        parsed[0].generated_assets,
        vec!["media/generated/gen-01-dsl-overview.svg"]
    );

    assert!(parse_json("{\"ok\": true, \"n\": -4.5, \"nil\": null}").is_ok());
    assert!(parse_json("{broken").is_err());
    assert_eq!(json_escape("a\"b\nc\\d"), "\"a\\\"b\\nc\\\\d\"");
}

#[test]
fn png_parser_and_ir_validate_dimensions_and_slide_counts() {
    let dims = read_png_dimensions(&fake_png(1500, 1125)).unwrap();
    assert_eq!(dims.width_px, 1500);
    assert_eq!(dims.height_px, 1125);
    assert!(read_png_dimensions(b"not-a-png").is_err());
    assert!(read_png_dimensions(&fake_png(0, 100)).is_err());

    let ir = build_ir(
        vec![fake_png(1500, 1125), fake_png(1500, 1125)],
        vec![],
        150,
        Some(2),
    )
    .unwrap();
    assert!((ir.width_cm - 25.4).abs() < 0.01);
    assert!((ir.height_cm - 19.05).abs() < 0.01);
    assert_eq!(ir.slides[0].title, "Слайд 1");
    assert_eq!(ir.slides[1].title, "Слайд 2");

    assert!(build_ir(vec![fake_png(1500, 1125)], vec![], 150, Some(2)).is_err());
    assert!(build_ir(
        vec![fake_png(1500, 1125), fake_png(1000, 1000)],
        vec![],
        150,
        None
    )
    .is_err());
}

#[test]
fn zip_and_odp_builder_produce_valid_odf_structure() {
    // Известный стандартный вектор IEEE 802.3 CRC-32: crc32("123456789") == 0xCBF43926
    assert_eq!(crc32(b"123456789"), 0xCBF4_3926);

    let mut zip = ZipBuilder::new();
    zip.add_entry(
        "mimetype",
        b"application/vnd.oasis.opendocument.presentation",
    )
    .unwrap();
    let bytes = zip.finish().unwrap();
    assert!(bytes.starts_with(&[0x50, 0x4B, 0x03, 0x04]));

    let meta = SlideMeta {
        number: 1,
        part: "Часть I".into(),
        title: "Тест <ПОЯ & DSL>".into(),
        text: vec!["Строка с \"кавычками\" и 'апострофом'".into()],
        legacy_assets: vec!["legacy.png".into()],
        generated_assets: vec!["gen.svg".into()],
    };
    let ir = build_ir(vec![fake_png(1500, 1125)], vec![meta], 150, Some(1)).unwrap();
    let odp = build_odp(&ir).unwrap();
    let odp_text = String::from_utf8_lossy(&odp);
    assert!(odp_text.contains("application/vnd.oasis.opendocument.presentation"));
    assert!(odp_text.contains("Тест &lt;ПОЯ &amp; DSL&gt;"));
    assert!(odp_text.contains("Pictures/slide-01.png"));
    assert_eq!(xml_escape("a<b&c>d\u{0001}"), "a&lt;b&amp;c&gt;d");
}

#[test]
fn end_to_end_compiles_typst_to_ms_cfb_ppt() {
    let tmp = TempDirGuard::new("typst2ppt-e2e").unwrap();
    let typ = tmp.path.join("sample.typ");
    let out_ppt = tmp.path.join("sample.ppt");
    let out_pdf = tmp.path.join("sample.pdf");
    let out_odp = tmp.path.join("sample.odp");
    let slides_dir = tmp.path.join("slides");
    let manifest = tmp.path.join("manifest.json");

    fs::write(
        &typ,
        r##"
#set page(width: 720pt, height: 540pt, margin: 36pt, fill: rgb("#072442"))
#set text(font: ("Arial", "Liberation Sans", "DejaVu Sans"), fill: white, size: 22pt)
#metadata((
  number: 1,
  part: "Введение",
  title: "Предметно-ориентированный подход",
  text: ("Автоматическая сборка из Typst",),
  legacy_assets: (),
  generated_assets: (),
)) <poya-slide>
= Предметно-ориентированный подход
Автоматическая сборка из Typst
#pagebreak()
#metadata((
  number: 2,
  part: "Итог",
  title: "Компилятор на Rust",
  text: ("Выходной формат .ppt",),
  legacy_assets: (),
  generated_assets: (),
)) <poya-slide>
= Компилятор на Rust
Выходной формат .ppt
"##,
    )
    .unwrap();

    let CliAction::Run(args) = parse_args([
        "typst2ppt".into(),
        typ.to_string_lossy().into_owned(),
        "-o".into(),
        out_ppt.to_string_lossy().into_owned(),
        "--root".into(),
        tmp.path.to_string_lossy().into_owned(),
        "--pdf".into(),
        out_pdf.to_string_lossy().into_owned(),
        "--odp".into(),
        out_odp.to_string_lossy().into_owned(),
        "--slides-dir".into(),
        slides_dir.to_string_lossy().into_owned(),
        "--ppi".into(),
        "96".into(),
        "--expected-slides".into(),
        "2".into(),
        "--manifest".into(),
        manifest.to_string_lossy().into_owned(),
    ])
    .unwrap() else {
        panic!("ожидался CliAction::Run");
    };

    let report = compile_typst_to_ppt(&args).unwrap();
    assert_eq!(report.slides, 2);
    assert!(out_ppt.is_file());
    assert!(out_pdf.is_file());
    assert!(out_odp.is_file());
    assert!(slides_dir.join("slide-01.png").is_file());
    assert!(slides_dir.join("slide-02.png").is_file());
    assert!(manifest.is_file());

    let ppt_bytes = fs::read(&out_ppt).unwrap();
    assert!(ppt_bytes.starts_with(&MS_CFB_MAGIC));
    assert!(verify_ms_cfb_magic(&ppt_bytes).is_ok());
    assert!(verify_ms_cfb_magic(b"bad").is_err());

    let manifest_text = fs::read_to_string(&manifest).unwrap();
    assert!(manifest_text.contains("\"slides\": 2"));
    assert!(manifest_text.contains("Компилятор на Rust"));
}
