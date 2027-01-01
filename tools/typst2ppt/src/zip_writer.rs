const LOCAL_FILE_SIG: u32 = 0x0403_4B50;
const CENTRAL_DIR_SIG: u32 = 0x0201_4B50;
const EOCD_SIG: u32 = 0x0605_4B50;
const FLAG_UTF8: u16 = 0x0800;
const METHOD_STORED: u16 = 0;
const DOS_TIME: u16 = 0x0000;
const DOS_DATE: u16 = 0x0021; // 1980-01-01 для детерминированности сборки

pub fn crc32(data: &[u8]) -> u32 {
    let mut crc: u32 = 0xFFFF_FFFF;
    for &byte in data {
        crc ^= byte as u32;
        for _ in 0..8 {
            let mask = (crc & 1).wrapping_neg();
            crc = (crc >> 1) ^ (0xEDB8_8320 & mask);
        }
    }
    !crc
}

struct EntryRecord {
    name: Vec<u8>,
    crc: u32,
    size: u32,
    offset: u32,
}

#[derive(Default)]
pub struct ZipBuilder {
    buf: Vec<u8>,
    records: Vec<EntryRecord>,
}

impl ZipBuilder {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn add_entry(&mut self, name: &str, data: &[u8]) -> Result<(), String> {
        let name_bytes = name.as_bytes();
        let name_len = u16::try_from(name_bytes.len())
            .map_err(|_| format!("Слишком длинное имя файла в ZIP: {name}"))?;
        let size = u32::try_from(data.len())
            .map_err(|_| format!("Файл {name} превышает предел PKZIP 4 ГБ"))?;
        let offset = u32::try_from(self.buf.len())
            .map_err(|_| "Размер ZIP превышает предел 4 ГБ".to_string())?;
        let crc = crc32(data);

        // Заголовок локального файла (Local File Header, 30 байт + имя)
        self.buf.extend_from_slice(&LOCAL_FILE_SIG.to_le_bytes());
        self.buf.extend_from_slice(&20u16.to_le_bytes()); // version needed: 2.0
        self.buf.extend_from_slice(&FLAG_UTF8.to_le_bytes());
        self.buf.extend_from_slice(&METHOD_STORED.to_le_bytes());
        self.buf.extend_from_slice(&DOS_TIME.to_le_bytes());
        self.buf.extend_from_slice(&DOS_DATE.to_le_bytes());
        self.buf.extend_from_slice(&crc.to_le_bytes());
        self.buf.extend_from_slice(&size.to_le_bytes());
        self.buf.extend_from_slice(&size.to_le_bytes());
        self.buf.extend_from_slice(&name_len.to_le_bytes());
        self.buf.extend_from_slice(&0u16.to_le_bytes()); // extra len = 0 (важно для ODF mimetype)
        self.buf.extend_from_slice(name_bytes);
        self.buf.extend_from_slice(data);

        self.records.push(EntryRecord {
            name: name_bytes.to_vec(),
            crc,
            size,
            offset,
        });
        Ok(())
    }

    pub fn finish(mut self) -> Result<Vec<u8>, String> {
        let cd_offset = u32::try_from(self.buf.len())
            .map_err(|_| "Размер ZIP превышает предел 4 ГБ".to_string())?;
        let entry_count = u16::try_from(self.records.len())
            .map_err(|_| "Слишком много записей в ZIP".to_string())?;

        for rec in &self.records {
            let name_len = rec.name.len() as u16;
            self.buf.extend_from_slice(&CENTRAL_DIR_SIG.to_le_bytes());
            self.buf.extend_from_slice(&20u16.to_le_bytes()); // version made by
            self.buf.extend_from_slice(&20u16.to_le_bytes()); // version needed
            self.buf.extend_from_slice(&FLAG_UTF8.to_le_bytes());
            self.buf.extend_from_slice(&METHOD_STORED.to_le_bytes());
            self.buf.extend_from_slice(&DOS_TIME.to_le_bytes());
            self.buf.extend_from_slice(&DOS_DATE.to_le_bytes());
            self.buf.extend_from_slice(&rec.crc.to_le_bytes());
            self.buf.extend_from_slice(&rec.size.to_le_bytes());
            self.buf.extend_from_slice(&rec.size.to_le_bytes());
            self.buf.extend_from_slice(&name_len.to_le_bytes());
            self.buf.extend_from_slice(&0u16.to_le_bytes()); // extra len
            self.buf.extend_from_slice(&0u16.to_le_bytes()); // comment len
            self.buf.extend_from_slice(&0u16.to_le_bytes()); // disk number start
            self.buf.extend_from_slice(&0u16.to_le_bytes()); // internal file attrs
            self.buf.extend_from_slice(&0u32.to_le_bytes()); // external file attrs
            self.buf.extend_from_slice(&rec.offset.to_le_bytes());
            self.buf.extend_from_slice(&rec.name);
        }

        let cd_size = u32::try_from(self.buf.len())
            .map_err(|_| "Размер ZIP превышает предел 4 ГБ".to_string())?
            - cd_offset;

        self.buf.extend_from_slice(&EOCD_SIG.to_le_bytes());
        self.buf.extend_from_slice(&0u16.to_le_bytes()); // disk number
        self.buf.extend_from_slice(&0u16.to_le_bytes()); // cd start disk
        self.buf.extend_from_slice(&entry_count.to_le_bytes());
        self.buf.extend_from_slice(&entry_count.to_le_bytes());
        self.buf.extend_from_slice(&cd_size.to_le_bytes());
        self.buf.extend_from_slice(&cd_offset.to_le_bytes());
        self.buf.extend_from_slice(&0u16.to_le_bytes()); // comment len

        Ok(self.buf)
    }
}
