use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

pub const MS_CFB_MAGIC: [u8; 8] = [0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1];

pub struct TempDirGuard {
    pub path: PathBuf,
}

impl TempDirGuard {
    pub fn new(prefix: &str) -> Result<Self, String> {
        let pid = std::process::id();
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        let dir = std::env::temp_dir().join(format!("{prefix}-{pid}-{nanos}"));
        fs::create_dir_all(&dir).map_err(|e| {
            format!(
                "Не удалось создать временный каталог {}: {e}",
                dir.display()
            )
        })?;
        Ok(Self { path: dir })
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

pub fn write_atomic(target: &Path, bytes: &[u8]) -> Result<(), String> {
    if let Some(parent) = target.parent() {
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(parent)
                .map_err(|e| format!("Не удалось создать каталог {}: {e}", parent.display()))?;
        }
    }
    let parent_dir = target
        .parent()
        .filter(|p| !p.as_os_str().is_empty())
        .unwrap_or_else(|| Path::new("."));
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let file_name = target
        .file_name()
        .and_then(|n| n.to_str())
        .unwrap_or("output");
    let tmp = parent_dir.join(format!(".{file_name}.{}.tmp", nanos));
    fs::write(&tmp, bytes)
        .map_err(|e| format!("Ошибка записи временного файла {}: {e}", tmp.display()))?;
    if let Err(err) = fs::rename(&tmp, target) {
        let _ = fs::remove_file(&tmp);
        return Err(format!(
            "Не удалось атомарно переместить {} -> {}: {err}",
            tmp.display(),
            target.display()
        ));
    }
    Ok(())
}

pub fn verify_ms_cfb_magic(bytes: &[u8]) -> Result<(), String> {
    if bytes.len() < MS_CFB_MAGIC.len() || bytes[..8] != MS_CFB_MAGIC {
        return Err(
            "Выходной файл .ppt не имеет заголовка MS-CFB (D0 CF 11 E0 A1 B1 1A E1)".to_string(),
        );
    }
    Ok(())
}

pub fn convert_odp_to_ppt(odp_bytes: &[u8], out_ppt: &Path) -> Result<usize, String> {
    let tmp = TempDirGuard::new("typst2ppt-lo")?;
    let odp_path = tmp.path.join("deck.odp");
    let lo_profile = tmp.path.join("lo-profile");
    let out_dir = tmp.path.join("out");
    fs::create_dir_all(&lo_profile).map_err(|e| e.to_string())?;
    fs::create_dir_all(&out_dir).map_err(|e| e.to_string())?;
    fs::write(&odp_path, odp_bytes).map_err(|e| format!("Ошибка записи временного ODP: {e}"))?;

    let env_arg = format!("-env:UserInstallation=file://{}", lo_profile.display());
    let output = Command::new("libreoffice")
        .arg("--headless")
        .arg(env_arg)
        .arg("--convert-to")
        .arg("ppt")
        .arg("--outdir")
        .arg(&out_dir)
        .arg(&odp_path)
        .output()
        .map_err(|e| format!("Не удалось запустить libreoffice: {e}"))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        let stdout = String::from_utf8_lossy(&output.stdout);
        return Err(format!(
            "LibreOffice завершился с ошибкой при конвертации в .ppt:\n{stdout}\n{stderr}"
        ));
    }

    let ppt_tmp = out_dir.join("deck.ppt");
    let ppt_bytes = fs::read(&ppt_tmp)
        .map_err(|e| format!("LibreOffice не создал {}: {e}", ppt_tmp.display()))?;
    verify_ms_cfb_magic(&ppt_bytes)?;
    write_atomic(out_ppt, &ppt_bytes)?;
    Ok(ppt_bytes.len())
}
