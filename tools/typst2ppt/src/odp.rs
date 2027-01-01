use std::fmt::Write as _;

use crate::ir::PresentationIr;
use crate::zip_writer::ZipBuilder;

const ODF_MIME: &str = "application/vnd.oasis.opendocument.presentation";

pub fn xml_escape(input: &str) -> String {
    let mut out = String::with_capacity(input.len());
    for ch in input.chars() {
        match ch {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&apos;"),
            // Допустимые управляющие символы XML 1.0: \t, \n, \r
            c if (c as u32) < 0x20 && !matches!(c, '\t' | '\n' | '\r') => {}
            c => out.push(c),
        }
    }
    out
}

fn render_styles_xml(width_cm: f64, height_cm: f64) -> String {
    format!(
        r#"<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
  xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
  office:version="1.2">
  <office:styles/>
  <office:automatic-styles>
    <style:page-layout style:name="PM1">
      <style:page-layout-properties fo:margin-top="0cm" fo:margin-bottom="0cm"
        fo:margin-left="0cm" fo:margin-right="0cm"
        fo:page-width="{width_cm:.3}cm" fo:page-height="{height_cm:.3}cm"
        style:print-orientation="landscape"/>
    </style:page-layout>
    <style:style style:name="dp1" style:family="drawing-page"/>
  </office:automatic-styles>
  <office:master-styles>
    <style:master-page style:name="Default" style:page-layout-name="PM1" draw:style-name="dp1"
      xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"/>
  </office:master-styles>
</office:document-styles>
"#
    )
}

fn render_content_xml(ir: &PresentationIr) -> String {
    let mut pages_xml = String::new();
    let text_w = (ir.width_cm - 2.0).max(1.0);
    let text_h = (ir.height_cm - 2.0).max(1.0);

    for slide in &ir.slides {
        let pic_href = format!("Pictures/slide-{:02}.{}", slide.number, slide.embed_ext);
        let title_esc = xml_escape(&slide.title);

        let mut hidden_paras = String::new();
        if !slide.title.is_empty() {
            let _ = writeln!(hidden_paras, "          <text:p>{title_esc}</text:p>");
        }
        for line in &slide.text {
            let line_esc = xml_escape(line);
            let _ = writeln!(hidden_paras, "          <text:p>{line_esc}</text:p>");
        }
        if hidden_paras.is_empty() {
            let _ = writeln!(
                hidden_paras,
                "          <text:p>Слайд {}</text:p>",
                slide.number
            );
        }

        let mut notes_paras = String::new();
        let _ = writeln!(
            notes_paras,
            "          <text:p>Слайд {}: {}</text:p>",
            slide.number, title_esc
        );
        if !slide.part.is_empty() {
            let _ = writeln!(
                notes_paras,
                "          <text:p>Раздел: {}</text:p>",
                xml_escape(&slide.part)
            );
        }
        for line in &slide.text {
            let _ = writeln!(
                notes_paras,
                "          <text:p>{}</text:p>",
                xml_escape(line)
            );
        }
        if !slide.legacy_assets.is_empty() {
            let joined = xml_escape(&slide.legacy_assets.join(", "));
            let _ = writeln!(
                notes_paras,
                "          <text:p>Исходная графика: {joined}</text:p>"
            );
        }
        if !slide.generated_assets.is_empty() {
            let joined = xml_escape(&slide.generated_assets.join(", "));
            let _ = writeln!(
                notes_paras,
                "          <text:p>Новые схемы: {joined}</text:p>"
            );
        }

        let _ = write!(
            pages_xml,
            r#"      <draw:page draw:name="Slide{num}" draw:style-name="dp1" draw:master-page-name="Default">
        <draw:frame svg:width="{text_w:.3}cm" svg:height="{text_h:.3}cm" svg:x="1.000cm" svg:y="1.000cm">
          <draw:text-box>
{hidden_paras}          </draw:text-box>
        </draw:frame>
        <draw:frame svg:width="{w:.3}cm" svg:height="{h:.3}cm" svg:x="0.000cm" svg:y="0.000cm">
          <draw:image xlink:href="{pic_href}" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/>
        </draw:frame>
        <presentation:notes draw:style-name="dp1">
          <draw:frame svg:width="18.000cm" svg:height="12.000cm" svg:x="1.500cm" svg:y="13.000cm">
            <draw:text-box>
{notes_paras}            </draw:text-box>
          </draw:frame>
        </presentation:notes>
      </draw:page>
"#,
            num = slide.number,
            w = ir.width_cm,
            h = ir.height_cm,
        );
    }

    format!(
        r#"<?xml version="1.0" encoding="UTF-8"?>
<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
  xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
  xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"
  xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
  xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"
  xmlns:xlink="http://www.w3.org/1999/xlink"
  office:version="1.2">
  <office:automatic-styles>
    <style:style style:name="dp1" style:family="drawing-page"/>
  </office:automatic-styles>
  <office:body>
    <office:presentation>
{pages_xml}    </office:presentation>
  </office:body>
</office:document-content>
"#
    )
}

fn render_manifest_xml(ir: &PresentationIr) -> String {
    let mut entries = String::new();
    for slide in &ir.slides {
        let _ = writeln!(
            entries,
            r#"  <manifest:file-entry manifest:full-path="Pictures/slide-{:02}.{}" manifest:media-type="{}"/>"#,
            slide.number, slide.embed_ext, slide.embed_mime
        );
    }
    format!(
        r#"<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">
  <manifest:file-entry manifest:full-path="/" manifest:media-type="{ODF_MIME}"/>
  <manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>
{entries}</manifest:manifest>
"#
    )
}

pub fn build_odp(ir: &PresentationIr) -> Result<Vec<u8>, String> {
    let mut zip = ZipBuilder::new();
    // По спецификации ODF 1.2 (§3.3) файл mimetype должен идти первым и без сжатия.
    zip.add_entry("mimetype", ODF_MIME.as_bytes())?;
    zip.add_entry(
        "styles.xml",
        render_styles_xml(ir.width_cm, ir.height_cm).as_bytes(),
    )?;
    zip.add_entry("content.xml", render_content_xml(ir).as_bytes())?;
    zip.add_entry("META-INF/manifest.xml", render_manifest_xml(ir).as_bytes())?;

    for slide in &ir.slides {
        let entry_name = format!("Pictures/slide-{:02}.{}", slide.number, slide.embed_ext);
        zip.add_entry(&entry_name, &slide.embed_bytes)?;
    }

    zip.finish()
}
