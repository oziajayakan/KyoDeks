#![windows_subsystem = "windows"]
mod engine;
mod ui;
mod thumb;
use eframe::egui;
use engine::Cmd;
use std::{path::{Path, PathBuf}, process::Command, sync::mpsc::{channel, Receiver, Sender}, os::windows::process::CommandExt};

#[derive(PartialEq, Clone, Copy)] enum Page { Home, Library, Add, Settings }
const LOGO: &[u8] = include_bytes!("../assets/logo.rgba");

struct App {
    page: Page,
    videos: Vec<String>,
    active: Option<String>,
    battery: bool,
    cover: bool,
    mute: bool,
    autostart: bool,
    search: String,
    note: String,
    tx: Sender<Cmd>,
    logo: egui::TextureHandle,
    thumbs: ui::Thumbs,
    light: bool,
    folder: Option<String>,
    found: Vec<String>,
    ctx: egui::Context,
    scan_tx: Sender<(u64, Vec<String>)>,
    scan_rx: Receiver<(u64, Vec<String>)>,
    scan_id: u64,
    scanning: bool,
}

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
        let ctx = cc.egui_ctx.clone();
        ui::fonts(&ctx);
        let logo = ctx.load_texture("logo", egui::ColorImage::from_rgba_unmultiplied([128, 128], LOGO), Default::default());
        let tx = engine::client();
        let (scan_tx, scan_rx) = channel();
        let mut a = App { page: Page::Home, videos: vec![], active: None, battery: true, cover: true, mute: true, autostart: false, search: String::new(), note: String::new(), tx, logo, thumbs: ui::Thumbs::new(), light: false, folder: None, found: vec![], ctx: ctx.clone(), scan_tx, scan_rx, scan_id: 0, scanning: false };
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
        ui::theme(&ctx, a.light);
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
    /// Baca semua video di folder pilihan, termasuk subfolder, di thread terpisah.
    fn scan(&mut self) {
        self.scan_id += 1;
        let id = self.scan_id;
        self.found.clear();
        self.scanning = true;
        let folder = self.folder.clone();
        let tx = self.scan_tx.clone();
        let ctx = self.ctx.clone();
        std::thread::spawn(move || {
            let mut out = Vec::new();
            if let Some(f) = folder { walk(Path::new(&f), 3, &mut out); }
            out.sort_by_key(|p| name(p).to_lowercase());
            let _ = tx.send((id, out));
            ctx.request_repaint();
        });
    }
    fn poll_scan(&mut self) {
        while let Ok((id, out)) = self.scan_rx.try_recv() {
            if id == self.scan_id { self.found = out; self.scanning = false; }
        }
    }
    fn autostart(&self) {
        let mut c = Command::new("reg");
        c.creation_flags(0x0800_0000);
        let key = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run";
        if self.autostart {
            let exe = std::env::current_exe().unwrap_or_default();
            // Proses latar saja: tray + wallpaper jalan tanpa membuka jendela.
            c.args(["add", key, "/v", "Kyodeks", "/d", &format!("\"{}\" --engine", exe.display()), "/f"]);
        } else { c.args(["delete", key, "/v", "Kyodeks", "/f"]); }
        let _ = c.status();
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _: &mut eframe::Frame) {
        self.poll_scan();
        // Menutup jendela hanya menutup GUI; proses latar (--engine) tetap memutar wallpaper.
        self.draw(ctx);
    }
    fn on_exit(&mut self, _: Option<&eframe::glow::Context>) {}
}

fn main() -> eframe::Result {
    let args: Vec<String> = std::env::args().collect();
    // --engine: proses latar (tray + wallpaper). --tray dipertahankan untuk entri autostart lama.
    if args.iter().any(|a| a == "--engine" || a == "--tray") { engine::run_engine(); return Ok(()); }
    let Some(_single) = ui::single_instance() else { return Ok(()); };
    engine::ensure_running();
    let icon = egui::IconData { rgba: LOGO.to_vec(), width: 128, height: 128 };
    let o = eframe::NativeOptions { viewport: egui::ViewportBuilder::default().with_inner_size([1040.0, 680.0]).with_min_inner_size([760.0, 520.0]).with_icon(icon), ..Default::default() };
    eframe::run_native("Kyodeks", o, Box::new(|cc| Ok(Box::new(App::new(cc)))))
}
