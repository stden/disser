const PNG_SIG: [u8; 8] = [0x89, b'P', b'N', b'G', 0x0D, 0x0A, 0x1A, 0x0A];

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct PngDimensions {
    pub width_px: u32,
    pub height_px: u32,
}

pub fn read_png_dimensions(bytes: &[u8]) -> Result<PngDimensions, String> {
    if bytes.len() < 24 {
        return Err(format!(
            "Файл PNG слишком короткий ({} байт, минимум 24)",
            bytes.len()
        ));
    }
    if bytes[..8] != PNG_SIG {
        return Err("Некорректная 8-байтовая сигнатура PNG".to_string());
    }
    if &bytes[12..16] != b"IHDR" {
        return Err("Первый чанк PNG не является IHDR".to_string());
    }
    let width_px = u32::from_be_bytes([bytes[16], bytes[17], bytes[18], bytes[19]]);
    let height_px = u32::from_be_bytes([bytes[20], bytes[21], bytes[22], bytes[23]]);
    if width_px == 0 || height_px == 0 {
        return Err(format!(
            "Некорректные размеры PNG IHDR: {width_px}x{height_px}"
        ));
    }
    Ok(PngDimensions {
        width_px,
        height_px,
    })
}
