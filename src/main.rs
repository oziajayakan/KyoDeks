#![windows_subsystem = "windows"]
mod engine;
mod ui;
mod thumb;
use eframe::egui;
use engine::Cmd;
use std::{path::{Path, PathBuf}, process::Command, sync::mpsc::{channel, Sender}, os::windows::process::CommandExt};

#[derive(PartialEq, Clone, Copy)] enum Page { Home, Library, Add, Settings }
const LOGO: &[u8] = include_bytes!("../assets/logo.rgba");

struct App { page: Page, videos: Vec<String>, active: Option<String>, battery: bool, cover: bool, mute: bool, autostart: bool, search: String, note: String, tx: Sender<Cmd>, logo: egui::TextureHandle, thumbs: ui::Thumbs, light: bool, hwnd: isize, frames: u32, folder: Option<String>, found: Vec<String> }

fn config() -> PathBuf { let d = PathBuf::from(std::env::var("APPDATA").unwrap_or_default()).join("Kyodeks"); let _ = std::fs::create_dir_all(&d); d.join("config.txt") }
fn name(p: &str) -> String { Path::new(p).file_stem().map(|s| s.to_string_lossy().into_owned()).unwrap_or_default() }

fn supported(p: &Path) -> bool { p.extension().and_then(|e| e.to_str()).is_some_and(|e| ["mp4", "wmv", "mov", "m4v"].contains(&e.to_lowercase().as_str())) }
fn walk(dir: &Path, depth: u8, out: &mut Vec<String>) {
    for e in std::fs::read_dir(dir).into_iter().flatten().flatten() {
        let p = e.path();
        if e.file_type().is_ok_and(|t| t.is_dir()) { if depth > 0 { walk(&p, depth - 1, out); } }
        else if supported(&p) { out.push(p.to_string_lossy().into_owned()); }
    }
}

impl App {
    fn new(cc: &eframe::CreationContext) -> Self {
        ui::fonts(&cc.egui_ctx);
        let logo = cc.egui_ctx.load_texture("logo", egui::ColorImage::from_rgba_unmultiplied([128, 128], LOGO), Default::default());
        let (tx, rx) = channel();
        let hwnd = match raw_window_handle::HasWindowHandle::window_handle(cc).map(|h| h.as_raw()) { Ok(raw_window_handle::RawWindowHandle::Win32(h)) => h.hwnd.get(), _ => 0 };
        std::thread::spawn(move || engine::run(rx, hwnd));
        let mut a = App { page: Page::Home, videos: vec![], active: None, battery: true, cover: true, mute: true, autostart: false, search: String::new(), note: String::new(), tx, logo, thumbs: ui::Thumbs::new(), light: false, hwnd, frames: 0, folder: None, found: vec![] };
        for line in std::fs::read_to_string(config()).unwrap_or_default().lines() {
            match line.split_once('=') {
                Some(("video", p)) => a.videos.push(p.into()),
                Some(("active", p)) => a.active = Some(p.into()),
                Some(("battery", x)) => a.battery = x == "true",
                Some(("cover", x)) => a.cover = x == "true",
                Some(("mute", x)) => a.mute = x == "true",
                Some(("autostart", x)) => a.autostart = x == "true",
                Some(("folder", p)) => a.folder = Some(p.into()),
                Some(("light", x)) => a.light = x == "true",
                _ => {}
            }
        }
        ui::theme(&cc.egui_ctx, a.light);
        a.scan();
        a.apply_settings();
        if let Some(p) = a.active.clone() { a.play(p); }
        a
    }
    fn persist(&self) {
        let mut s = format!("battery={}\ncover={}\nmute={}\nautostart={}\n", self.battery, self.cover, self.mute, self.autostart);
        s += &format!("light={}\n", self.light);
        if let Some(f) = &self.folder { s += &format!("folder={f}\n"); }
        for v in &self.videos { s += &format!("video={v}\n"); }
        if let Some(a) = &self.active { s += &format!("active={a}\n"); }
        let _ = std::fs::write(config(), s);
    }
    fn apply_settings(&self) { let _ = self.tx.send(Cmd::Settings { battery_pause: self.battery, cover_pause: self.cover, mute: self.mute }); }
    fn play(&mut self, p: String) {
        if !Path::new(&p).exists() { self.note = "File video tidak ditemukan".into(); return; }
        let _ = self.tx.send(Cmd::Play(p.clone())); self.active = Some(p); self.note.clear(); self.persist();
    }
    fn add(&mut self, p: PathBuf) {
        let ok = p.extension().and_then(|e| e.to_str()).is_some_and(|e| ["mp4", "wmv", "mov", "m4v"].contains(&e.to_lowercase().as_str()));
        if !ok { self.note = "Pakai video MP4, M4V, MOV, atau WMV".into(); return; }
        let s = p.to_string_lossy().into_owned();
        if !self.videos.contains(&s) { self.videos.push(s.clone()); }
        self.page = Page::Library; self.play(s);
    }
    /// Baca semua video di folder pilihan, termasuk subfolder.
    fn scan(&mut self) {
        self.found.clear();
        if let Some(f) = &self.folder { walk(Path::new(f), 3, &mut self.found); }
        self.found.sort_by_key(|p| name(p).to_lowercase());
    }
    fn autostart(&self) {
        let mut c = Command::new("reg");
        c.creation_flags(0x0800_0000);
        let key = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run";
        if self.autostart {
            let exe = std::env::current_exe().unwrap_or_default();
            c.args(["add", key, "/v", "Kyodeks", "/d", &format!("\"{}\" --tray", exe.display()), "/f"]);
        } else { c.args(["delete", key, "/v", "Kyodeks", "/f"]); }
        let _ = c.status();
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _: &mut eframe::Frame) {
        if ctx.input(|i| i.viewport().close_requested()) { ctx.send_viewport_cmd(egui::ViewportCommand::CancelClose); ui::hide(self.hwnd); }
        // Dimulai bersama Windows: langsung ke tray
        if self.frames < 3 { self.frames += 1; if self.frames == 3 && std::env::args().any(|a| a == "--tray") { ui::hide(self.hwnd); } ctx.request_repaint(); }
        self.draw(ctx);
    }
    fn on_exit(&mut self, _: Option<&eframe::glow::Context>) { let _ = self.tx.send(Cmd::Stop); std::thread::sleep(std::time::Duration::from_millis(800)); }
}

fn main() -> eframe::Result {
    if ui::already_running() { return Ok(()); }
    let icon = egui::IconData { rgba: LOGO.to_vec(), width: 128, height: 128 };
    let o = eframe::NativeOptions { viewport: egui::ViewportBuilder::default().with_inner_size([1040.0, 680.0]).with_min_inner_size([760.0, 520.0]).with_icon(icon), ..Default::default() };
    eframe::run_native("Kyodeks", o, Box::new(|cc| Ok(Box::new(App::new(cc)))))
}
