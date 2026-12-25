use std::path::{Path, PathBuf};
use std::process::Command;

/// Cari resource compiler yang tersedia:
/// 1. `KYODEKS_WINDRES` (path/command eksplisit)
/// 2. `x86_64-w64-mingw32-windres` / `windres` (MinGW)
/// 3. `rc.exe` (Windows SDK)
fn compile_resource(out: &Path) -> bool {
    let mut windres_cmds: Vec<String> = Vec::new();
    if let Ok(c) = std::env::var("KYODEKS_WINDRES") {
        if !c.trim().is_empty() {
            windres_cmds.push(c);
        }
    }
    windres_cmds.extend(["x86_64-w64-mingw32-windres".into(), "windres".into()]);

    let out_str = out.to_string_lossy().into_owned();
    for cmd in &windres_cmds {
        match Command::new(cmd).args(["app.rc", "-O", "coff", "-o", &out_str]).status() {
            Ok(s) if s.success() => return true,
            Ok(s) => panic!("{cmd} gagal saat mengompilasi resource (exit {s})"),
            Err(_) => continue,
        }
    }

    // ---- Windows SDK rc.exe ----
    let mut rc_candidates: Vec<PathBuf> = Vec::new();
    for name in ["rc.exe", "rc"] {
        rc_candidates.push(PathBuf::from(name));
    }
    let kits = std::env::var("ProgramFiles(x86)")
        .or_else(|_| std::env::var("ProgramFiles"))
        .unwrap_or_else(|_| r"C:\Program Files (x86)".into());
    let kits_bin = Path::new(&kits).join("Windows Kits").join("10").join("bin");
    if let Ok(entries) = std::fs::read_dir(&kits_bin) {
        let mut versions: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
        versions.sort();
        versions.reverse(); // versi SDK terbaru dulu
        for v in versions {
            let rc = v.join("x64").join("rc.exe");
            if rc.is_file() {
                rc_candidates.push(rc);
            }
        }
    }
    for rc in &rc_candidates {
        match Command::new(rc).args(["/nologo", "/fo", &out_str, "app.rc"]).status() {
            Ok(s) if s.success() => return true,
            Ok(s) => panic!("{} gagal saat mengompilasi resource (exit {s})", rc.display()),
            Err(_) => continue,
        }
    }
    false
}

fn main() {
    let out = PathBuf::from(std::env::var("OUT_DIR").unwrap()).join("res.o");
    for f in ["app.rc", "app.manifest", "assets/icon.ico"] {
        println!("cargo:rerun-if-changed={f}");
    }
    println!("cargo:rerun-if-env-changed=KYODEKS_WINDRES");

    if !compile_resource(&out) {
        panic!(
            "Resource compiler tidak ditemukan. Install MinGW-w64 (x86_64-w64-mingw32-windres), \
             Windows SDK (rc.exe), atau set env KYODEKS_WINDRES ke path compiler-nya."
        );
    }
    println!("cargo:rustc-link-arg-bins={}", out.display());
}
