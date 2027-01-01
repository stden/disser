use crate::json_eval::SlideMeta;
use crate::png::read_png_dimensions;

#[derive(Debug, Clone)]
pub struct SlideIr {
    pub number: usize,
    pub part: String,
    pub title: String,
    pub text: Vec<String>,
    pub legacy_assets: Vec<String>,
    pub generated_assets: Vec<String>,
    pub png_bytes: Vec<u8>,
    pub embed_bytes: Vec<u8>,
    pub embed_ext: &'static str,
    pub embed_mime: &'static str,
    pub width_px: u32,
    pub height_px: u32,
}

#[derive(Debug, Clone)]
pub struct PresentationIr {
    pub width_cm: f64,
    pub height_cm: f64,
    pub slides: Vec<SlideIr>,
}

pub fn build_ir(
    slide_pngs: Vec<Vec<u8>>,
    metadata: Vec<SlideMeta>,
    ppi: u16,
    expected_slides: Option<usize>,
) -> Result<PresentationIr, String> {
    if ppi == 0 {
        return Err("PPI должен быть больше нуля".to_string());
    }
    if slide_pngs.is_empty() {
        return Err("Typst не сгенерировал ни одного слайда".to_string());
    }
    if let Some(expected) = expected_slides {
        if slide_pngs.len() != expected {
            return Err(format!(
                "Ожидалось слайдов: {expected}, получено из Typst: {}",
                slide_pngs.len()
            ));
        }
    }

    let resolved_meta: Vec<SlideMeta> = if metadata.is_empty() {
        (1..=slide_pngs.len())
            .map(|n| SlideMeta {
                number: n,
                part: String::new(),
                title: format!("Слайд {n}"),
                text: Vec::new(),
                legacy_assets: Vec::new(),
                generated_assets: Vec::new(),
            })
            .collect()
    } else {
        if metadata.len() != slide_pngs.len() {
            return Err(format!(
                "Число метаданных <poya-slide> ({}) не совпадает с числом отрендеренных страниц ({})",
                metadata.len(),
                slide_pngs.len()
            ));
        }
        metadata
    };

    let mut base_dims: Option<(u32, u32)> = None;
    let mut slides = Vec::with_capacity(slide_pngs.len());

    for (idx, (png_bytes, meta)) in slide_pngs.into_iter().zip(resolved_meta).enumerate() {
        let dims = read_png_dimensions(&png_bytes)?;
        match base_dims {
            None => base_dims = Some((dims.width_px, dims.height_px)),
            Some((bw, bh)) => {
                if dims.width_px.abs_diff(bw) > 1 || dims.height_px.abs_diff(bh) > 1 {
                    return Err(format!(
                        "Несовпадающий размер слайда {}: {}x{} вместо {}x{}",
                        idx + 1,
                        dims.width_px,
                        dims.height_px,
                        bw,
                        bh
                    ));
                }
            }
        }
        if meta.number != idx + 1 {
            return Err(format!(
                "Нарушена нумерация метаданных слайда: на позиции {} указан number={}",
                idx + 1,
                meta.number
            ));
        }
        slides.push(SlideIr {
            number: meta.number,
            part: meta.part,
            title: meta.title,
            text: meta.text,
            legacy_assets: meta.legacy_assets,
            generated_assets: meta.generated_assets,
            embed_bytes: png_bytes.clone(),
            embed_ext: "png",
            embed_mime: "image/png",
            png_bytes,
            width_px: dims.width_px,
            height_px: dims.height_px,
        });
    }

    let (bw, bh) = base_dims.ok_or("Пустой список слайдов")?;
    let width_cm = (bw as f64 / ppi as f64) * 2.54;
    let height_cm = (bh as f64 / ppi as f64) * 2.54;

    Ok(PresentationIr {
        width_cm,
        height_cm,
        slides,
    })
}
