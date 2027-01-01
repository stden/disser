use std::path::Path;
use std::process::Command;

#[derive(Debug, Clone, PartialEq)]
pub enum JsonValue {
    Null,
    Bool(bool),
    Number(f64),
    String(String),
    Array(Vec<JsonValue>),
    Object(Vec<(String, JsonValue)>),
}

impl JsonValue {
    pub fn as_str(&self) -> Option<&str> {
        match self {
            JsonValue::String(s) => Some(s.as_str()),
            _ => None,
        }
    }

    pub fn as_f64(&self) -> Option<f64> {
        match self {
            JsonValue::Number(n) => Some(*n),
            _ => None,
        }
    }

    pub fn as_array(&self) -> Option<&[JsonValue]> {
        match self {
            JsonValue::Array(items) => Some(items.as_slice()),
            _ => None,
        }
    }

    pub fn get(&self, key: &str) -> Option<&JsonValue> {
        match self {
            JsonValue::Object(entries) => entries.iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }
}

struct Parser<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(src: &'a str) -> Self {
        Self {
            bytes: src.as_bytes(),
            pos: 0,
        }
    }

    fn skip_ws(&mut self) {
        while self.pos < self.bytes.len()
            && matches!(self.bytes[self.pos], b' ' | b'\n' | b'\r' | b'\t')
        {
            self.pos += 1;
        }
    }

    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.bytes.get(self.pos).copied()
    }

    fn parse_value(&mut self) -> Result<JsonValue, String> {
        let Some(ch) = self.peek() else {
            return Err("Неожиданный конец JSON".to_string());
        };
        match ch {
            b'n' => self.parse_literal(b"null", JsonValue::Null),
            b't' => self.parse_literal(b"true", JsonValue::Bool(true)),
            b'f' => self.parse_literal(b"false", JsonValue::Bool(false)),
            b'"' => self.parse_string().map(JsonValue::String),
            b'[' => self.parse_array(),
            b'{' => self.parse_object(),
            b'-' | b'0'..=b'9' => self.parse_number(),
            other => Err(format!(
                "Неожиданный символ '{}' в позиции {}",
                other as char, self.pos
            )),
        }
    }

    fn parse_literal(&mut self, expected: &[u8], val: JsonValue) -> Result<JsonValue, String> {
        if self.bytes[self.pos..].starts_with(expected) {
            self.pos += expected.len();
            Ok(val)
        } else {
            Err(format!("Некорректный литерал JSON в позиции {}", self.pos))
        }
    }

    fn parse_hex4(&mut self) -> Result<u16, String> {
        if self.pos + 4 > self.bytes.len() {
            return Err("Обрезанная \\uXXXX escape-последовательность".to_string());
        }
        let hex =
            std::str::from_utf8(&self.bytes[self.pos..self.pos + 4]).map_err(|e| e.to_string())?;
        self.pos += 4;
        u16::from_str_radix(hex, 16)
            .map_err(|_| format!("Некорректная hex-последовательность \\u{hex}"))
    }

    fn parse_string(&mut self) -> Result<String, String> {
        if self.bytes.get(self.pos) != Some(&b'"') {
            return Err(format!("Ожидалась кавычка в позиции {}", self.pos));
        }
        self.pos += 1;
        let mut out = String::new();
        while self.pos < self.bytes.len() {
            let b = self.bytes[self.pos];
            if b == b'"' {
                self.pos += 1;
                return Ok(out);
            }
            if b == b'\\' {
                self.pos += 1;
                let Some(&esc) = self.bytes.get(self.pos) else {
                    return Err("Незавершённая escape-последовательность".to_string());
                };
                self.pos += 1;
                match esc {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'b' => out.push('\u{0008}'),
                    b'f' => out.push('\u{000C}'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    b'u' => {
                        let code = self.parse_hex4()?;
                        if (0xD800..=0xDBFF).contains(&code) {
                            if self.bytes.get(self.pos..self.pos + 2) != Some(b"\\u") {
                                return Err("Ожидалась суррогатная пара UTF-16".to_string());
                            }
                            self.pos += 2;
                            let low = self.parse_hex4()?;
                            if !(0xDC00..=0xDFFF).contains(&low) {
                                return Err("Некорректный младший суррогат UTF-16".to_string());
                            }
                            let cp =
                                0x10000 + (((code as u32 - 0xD800) << 10) | (low as u32 - 0xDC00));
                            let ch = char::from_u32(cp)
                                .ok_or_else(|| "Некорректная кодовая точка Unicode".to_string())?;
                            out.push(ch);
                        } else {
                            let ch = char::from_u32(code as u32)
                                .ok_or_else(|| "Некорректный символ \\uXXXX".to_string())?;
                            out.push(ch);
                        }
                    }
                    other => {
                        return Err(format!("Неизвестный escape '\\{}'", other as char));
                    }
                }
            } else {
                let rest = std::str::from_utf8(&self.bytes[self.pos..])
                    .map_err(|e| format!("Некорректный UTF-8 в строке JSON: {e}"))?;
                let ch = rest.chars().next().ok_or("Пустой остаток строки")?;
                out.push(ch);
                self.pos += ch.len_utf8();
            }
        }
        Err("Незакрытая JSON-строка".to_string())
    }

    fn parse_number(&mut self) -> Result<JsonValue, String> {
        let start = self.pos;
        if self.bytes.get(self.pos) == Some(&b'-') {
            self.pos += 1;
        }
        while self.pos < self.bytes.len()
            && matches!(
                self.bytes[self.pos],
                b'0'..=b'9' | b'.' | b'e' | b'E' | b'+' | b'-'
            )
        {
            self.pos += 1;
        }
        let slice = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
        let val: f64 = slice
            .parse()
            .map_err(|_| format!("Некорректное число JSON: {slice}"))?;
        Ok(JsonValue::Number(val))
    }

    fn parse_array(&mut self) -> Result<JsonValue, String> {
        self.pos += 1; // '['
        let mut items = Vec::new();
        if self.peek() == Some(b']') {
            self.pos += 1;
            return Ok(JsonValue::Array(items));
        }
        loop {
            items.push(self.parse_value()?);
            match self.peek() {
                Some(b',') => self.pos += 1,
                Some(b']') => {
                    self.pos += 1;
                    return Ok(JsonValue::Array(items));
                }
                _ => return Err(format!("Ожидалась ',' или ']' в позиции {}", self.pos)),
            }
        }
    }

    fn parse_object(&mut self) -> Result<JsonValue, String> {
        self.pos += 1; // '{'
        let mut entries = Vec::new();
        if self.peek() == Some(b'}') {
            self.pos += 1;
            return Ok(JsonValue::Object(entries));
        }
        loop {
            self.skip_ws();
            let key = self.parse_string()?;
            if self.peek() != Some(b':') {
                return Err(format!("Ожидалось ':' после ключа в позиции {}", self.pos));
            }
            self.pos += 1;
            let val = self.parse_value()?;
            entries.push((key, val));
            match self.peek() {
                Some(b',') => self.pos += 1,
                Some(b'}') => {
                    self.pos += 1;
                    return Ok(JsonValue::Object(entries));
                }
                _ => return Err(format!("Ожидалась ',' или '}}' в позиции {}", self.pos)),
            }
        }
    }
}

pub fn parse_json(src: &str) -> Result<JsonValue, String> {
    let mut parser = Parser::new(src);
    let value = parser.parse_value()?;
    parser.skip_ws();
    if parser.pos != parser.bytes.len() {
        return Err(format!(
            "Лишние данные в конце JSON в позиции {}",
            parser.pos
        ));
    }
    Ok(value)
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SlideMeta {
    pub number: usize,
    pub part: String,
    pub title: String,
    pub text: Vec<String>,
    pub legacy_assets: Vec<String>,
    pub generated_assets: Vec<String>,
}

fn string_list(val: Option<&JsonValue>) -> Vec<String> {
    let Some(arr) = val.and_then(JsonValue::as_array) else {
        return Vec::new();
    };
    arr.iter()
        .filter_map(JsonValue::as_str)
        .map(str::to_string)
        .collect()
}

pub fn parse_slide_metadata(json_str: &str) -> Result<Vec<SlideMeta>, String> {
    let root = parse_json(json_str)?;
    let arr = root
        .as_array()
        .ok_or_else(|| "Ожидался JSON-массив метаданных <poya-slide>".to_string())?;
    let mut slides = Vec::with_capacity(arr.len());
    for (idx, item) in arr.iter().enumerate() {
        let num = item
            .get("number")
            .and_then(JsonValue::as_f64)
            .map(|n| n.round() as usize)
            .unwrap_or(idx + 1);
        let part = item
            .get("part")
            .and_then(JsonValue::as_str)
            .unwrap_or("")
            .to_string();
        let title = item
            .get("title")
            .and_then(JsonValue::as_str)
            .unwrap_or("")
            .to_string();
        slides.push(SlideMeta {
            number: num,
            part,
            title,
            text: string_list(item.get("text")),
            legacy_assets: string_list(item.get("legacy_assets")),
            generated_assets: string_list(item.get("generated_assets")),
        });
    }
    Ok(slides)
}

pub fn query_slide_metadata(input: &Path, root: &Path) -> Result<Vec<SlideMeta>, String> {
    let output = Command::new("typst")
        .arg("eval")
        .arg("query(<poya-slide>).map(it => it.value)")
        .arg("--root")
        .arg(root)
        .arg("--in")
        .arg(input)
        .output()
        .map_err(|e| format!("Не удалось запустить typst eval: {e}"))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        return Err(format!("Ошибка typst eval: {stderr}"));
    }
    let stdout = String::from_utf8(output.stdout)
        .map_err(|e| format!("Некорректный UTF-8 в выводе typst eval: {e}"))?;
    parse_slide_metadata(&stdout)
}

pub fn json_escape(raw: &str) -> String {
    let mut out = String::with_capacity(raw.len() + 2);
    out.push('"');
    for ch in raw.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}
