use super::*;
use eframe::egui::{pos2, vec2, Align2, Color32, FontId, Rect, RichText, Rounding, Sense, Ui};
use eframe::egui::{TextureHandle, Stroke, Mesh, Shape};
use windows::{core::w, Win32::{Foundation::*, System::Threading::CreateMutexW, UI::WindowsAndMessaging::*}};

const LAKE: Color32 = Color32::from_rgb(0x4A, 0x6C, 0xF7);

/// (latar, kaca, garis kaca, teks, teks redup)
fn pal(light: bool) -> (Color32, Color32, Color32, Color32, Color32) {
    let a = Color32::from_rgba_unmultiplied;
    if light { (a(236, 240, 255, 185), a(255, 255, 255, 165), a(255, 255, 255, 235), Color32::from_rgb(20, 24, 48), Color32::from_rgb(76, 84, 120)) }
    else { (a(7, 8, 18, 190), a(14, 16, 34, 150), a(150, 165, 255, 40), Color32::from_rgb(242, 244, 255), Color32::from_rgb(196, 201, 232)) }
}

pub struct Thumbs { busy: u8, map: std::collections::HashMap<String, Option<(TextureHandle, TextureHandle)>>, tx: Sender<(String, Option<egui::ColorImage>)>, rx: std::sync::mpsc::Receiver<(String, Option<egui::ColorImage>)> }
impl Thumbs {
    pub fn new() -> Self { let (tx, rx) = channel(); Self { busy: 0, map: Default::default(), tx, rx } }
    /// Dibuat di thread terpisah supaya UI tetap mulus.
    fn get(&mut self, ctx: &egui::Context, path: &str) -> Option<(TextureHandle, TextureHandle)> {
        while let Ok((p, img)) = self.rx.try_recv() {
            self.busy -= 1;
            let Some(img) = img else { continue };
            let small = crate::thumb::blur(&img);
            let t = (ctx.load_texture(&p, img, Default::default()), ctx.load_texture("blur", small, Default::default()));
            self.map.insert(p, Some(t));
        }
        if !self.map.contains_key(path) && self.busy < 2 {
            self.busy += 1;
            self.map.insert(path.into(), None);
            let (tx, p, ctx) = (self.tx.clone(), path.to_string(), ctx.clone());
            std::thread::spawn(move || { let i = crate::thumb::frame(&p); let _ = tx.send((p, i)); ctx.request_repaint(); });
        }
        self.map.get(path).cloned().flatten()
    }
}

/// Pegangan mutex proses GUI; `None` jika GUI sudah berjalan (jendelanya ditampilkan).
pub fn single_instance() -> Option<HANDLE> {
    unsafe {
        let m = CreateMutexW(None, false, w!("KyodeksSingle")).ok()?;
        if GetLastError() != ERROR_ALREADY_EXISTS { return Some(m); }
        if let Ok(h) = FindWindowW(None, w!("Kyodeks")) {
            let _ = ShowWindow(h, SW_SHOW);
            let _ = ShowWindow(h, SW_RESTORE);
            let _ = SetForegroundWindow(h);
        }
        None
    }
}

pub fn fonts(ctx: &egui::Context) {
    if let Ok(b) = std::fs::read(r"C:\Windows\Fonts\segoeui.ttf") {
        let mut f = egui::FontDefinitions::default();
        f.font_data.insert("segoe".into(), egui::FontData::from_owned(b));
        f.families.get_mut(&egui::FontFamily::Proportional).unwrap().insert(0, "segoe".into());
        ctx.set_fonts(f);
    }
}

pub fn theme(ctx: &egui::Context, light: bool) {
    let (_, glass, line, text, _) = pal(light);
    let mut v = if light { egui::Visuals::light() } else { egui::Visuals::dark() };
    v.override_text_color = Some(text);
    v.selection.bg_fill = LAKE;
    v.extreme_bg_color = glass;
    for w in [&mut v.widgets.inactive, &mut v.widgets.hovered, &mut v.widgets.active] { w.rounding = Rounding::same(10.0); w.bg_stroke = Stroke::new(1.0, line); }
    v.widgets.inactive.weak_bg_fill = glass; v.widgets.inactive.bg_fill = glass;
    v.widgets.hovered.weak_bg_fill = LAKE.gamma_multiply(0.55);
    ctx.set_visuals(v);
    ctx.send_viewport_cmd(egui::ViewportCommand::SetTheme(if light { egui::SystemTheme::Light } else { egui::SystemTheme::Dark }));
    ctx.style_mut(|s| { s.spacing.item_spacing = vec2(12.0, 12.0); s.spacing.button_padding = vec2(16.0, 8.0); s.spacing.icon_width = 20.0; s.animation_time = 0.18; });
}

/// Gambar mengisi penuh kotak tanpa gepeng.
fn cover(ui_ctx: &Ui, t: &TextureHandle, rect: Rect, round: f32) {
    let (img, frame) = (t.size_vec2().x / t.size_vec2().y, rect.width() / rect.height());
    let uv = Rect::from_center_size(pos2(0.5, 0.5), vec2((frame / img).min(1.0), (img / frame).min(1.0)));
    egui::Image::new((t.id(), rect.size())).uv(uv).rounding(round).paint_at(ui_ctx, rect);
}

impl App {
    fn art(&mut self, ui: &Ui, path: &str, rect: Rect) {
        let (_, glass, line, _, muted) = pal(self.light);
        if !ui.is_rect_visible(rect) { return; }
        match self.thumbs.get(ui.ctx(), path) {
            Some((t, _)) => cover(ui, &t, rect, if rect.height() < 60.0 { 8.0 } else { 14.0 }),
            None => {
                ui.painter().rect_filled(rect, 14.0, glass);
                if rect.width() > 100.0 { ui.painter().text(rect.center(), Align2::CENTER_CENTER, "Memuat pratinjau", FontId::proportional(13.0), muted); }
            }
        }
        ui.painter().rect_stroke(rect, 14.0, Stroke::new(1.0, line));
    }

    fn grid(&mut self, ui: &mut Ui) {
        let q = self.search.to_lowercase();
        let extra = self.videos.iter().filter(|v| !self.found.contains(v));
        let list: Vec<String> = self.found.iter().chain(extra).filter(|v| name(v).to_lowercase().contains(&q)).cloned().collect();
        if list.is_empty() {
            ui.label(RichText::new(if self.scanning { "Memindai folder..." } else if self.videos.is_empty() && self.found.is_empty() { "Belum ada wallpaper. Pilih folder di Library atau tambahkan video." } else { "Tidak ada yang cocok. Coba kata lain." }).color(pal(self.light).4));
            if self.videos.is_empty() && ui.button("Tambah video").clicked() { self.page = Page::Add; }
            return;
        }
        let avail = ui.available_width();
        let cols = ((avail + 16.0) / 236.0).floor().max(1.0);
        let w = (avail - 16.0 * (cols - 1.0)) / cols;
        let (mut play, mut remove) = (None, None);
        let (_, _, line, text, _) = pal(self.light);
        for row in list.chunks(cols as usize) {
            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 16.0;
                for v in row {
                    let (r, resp) = ui.allocate_exact_size(vec2(w, w * 9.0 / 16.0 + 32.0), Sense::click());
                    let pic = Rect::from_min_size(r.min, vec2(w, w * 9.0 / 16.0));
                    self.art(ui, v, pic);
                    let on = self.active.as_ref() == Some(v);
                    ui.painter().with_clip_rect(r).text(pos2(r.left() + 2.0, r.bottom() - 4.0), Align2::LEFT_BOTTOM, name(v), FontId::proportional(14.0), if on { LAKE } else { text });
                    if on { ui.painter().rect_stroke(pic, 14.0, Stroke::new(2.5_f32, LAKE)); }
                    if ui.rect_contains_pointer(r) {
                        let k = ui.ctx().animate_bool(resp.id, true);
                        ui.painter().rect_stroke(pic.expand(3.0 * k), 16.0, Stroke::new(1.5 * k, line));
                        let del = Rect::from_min_size(pos2(pic.right() - 72.0, pic.top() + 8.0), vec2(64.0, 28.0));
                        if !self.found.contains(v) && ui.put(del, egui::Button::new(RichText::new("Hapus").color(Color32::WHITE)).fill(Color32::from_black_alpha(170)).wrap_mode(egui::TextWrapMode::Extend)).clicked() { remove = Some(v.clone()); }
                    }
                    else { ui.ctx().animate_bool(resp.id, false); }
                    if resp.on_hover_cursor(egui::CursorIcon::PointingHand).clicked() { play = Some(v.clone()); }
                }
            });
        }
        if let Some(p) = remove {
            self.videos.retain(|v| *v != p);
            if self.active.as_ref() == Some(&p) { self.active = None; let _ = self.tx.send(Cmd::Stop); }
            self.persist();
        } else if let Some(p) = play { self.play(p); }
    }

    fn hero(&mut self, ui: &mut Ui) {
        let (_, glass, line, text, muted) = pal(self.light);
        let w = ui.available_width();
        let (r, _) = ui.allocate_exact_size(vec2(w, (w * 0.42).min(320.0)), Sense::hover());
        let (title, sub, tc, sc) = match self.active.clone() {
            Some(a) => {
                self.art(ui, &a, r);
                // gradasi halus agar judul terbaca
                let mut m = Mesh::default();
                for (i, (y, al)) in [(r.bottom() - 140.0, 0), (r.bottom() - 14.0, 205)].into_iter().enumerate() {
                    m.colored_vertex(pos2(r.left(), y), Color32::from_black_alpha(al));
                    m.colored_vertex(pos2(r.right(), y), Color32::from_black_alpha(al));
                    if i == 1 { m.add_triangle(0, 1, 2); m.add_triangle(1, 2, 3); }
                }
                ui.painter().add(Shape::mesh(m));
                let foot = Rect::from_min_max(pos2(r.left(), r.bottom() - 14.0), r.max);
                ui.painter().rect_filled(foot, Rounding { sw: 14.0, se: 14.0, ..Default::default() }, Color32::from_black_alpha(205));
                (name(&a), "Sedang terpasang di desktop", Color32::WHITE, Color32::from_white_alpha(190))
            }
            None => {
                ui.painter().rect(r, 14.0, glass, Stroke::new(1.0, line));
                let side = r.height() - 40.0;
                let logo = Rect::from_min_size(pos2(r.right() - side - 20.0, r.top() + 20.0), vec2(side, side));
                egui::Image::new((self.logo.id(), logo.size())).rounding(14.0).paint_at(ui, logo);
                ("Pasang wallpaper".into(), "Pilih video, lalu tutup jendela ini", text, muted)
            }
        };
        ui.painter().with_clip_rect(r).text(pos2(r.left() + 24.0, r.bottom() - 42.0), Align2::LEFT_BOTTOM, title, FontId::proportional(28.0), tc);
        ui.painter().text(pos2(r.left() + 24.0, r.bottom() - 18.0), Align2::LEFT_BOTTOM, sub, FontId::proportional(14.0), sc);
    }

    fn nav(&mut self, ui: &mut Ui, page: Page, label: &str) {
        let (r, resp) = ui.allocate_exact_size(vec2(ui.available_width(), 40.0), Sense::click());
        let on = self.page == page;
        let (_, glass, line, text, muted) = pal(self.light);
        let k = ui.ctx().animate_bool(resp.id, on || resp.hovered() || resp.has_focus());
        ui.painter().rect_filled(r, 12.0, LAKE.gamma_multiply(if on { 0.45 } else { 0.2 * k }));
        let _ = (glass, line);
                ui.painter().text(pos2(r.left() + 16.0, r.center().y), Align2::LEFT_CENTER, label, FontId::proportional(16.0), if on { text } else { muted });
        if resp.clicked() { self.page = page; if page == Page::Library { self.scan(); } }
    }

    pub fn draw(&mut self, ctx: &egui::Context) {
        if let Some(p) = ctx.input(|i| i.raw.dropped_files.first().and_then(|f| f.path.clone())) { self.add(p); }
        let (tint, glass, line, _, muted) = pal(self.light);
        let screen = ctx.screen_rect();
        let back = self.active.clone().and_then(|a| self.thumbs.get(ctx, &a)).map(|t| t.1);
        let bg = ctx.layer_painter(egui::LayerId::background());
        let back = back.unwrap_or_else(|| self.logo.clone());
        bg.image(back.id(), screen, Rect::from_min_max(pos2(0.2, 0.2), pos2(0.8, 0.8)), Color32::WHITE);
        bg.rect_filled(screen, 0.0, tint);
        let frame = |fill, m: f32| egui::Frame::none().fill(fill).inner_margin(egui::Margin::same(m));
        let card = |m: f32| frame(glass, m).rounding(18.0).stroke(Stroke::new(1.0, line));
        egui::TopBottomPanel::bottom("now").show_separator_line(false).frame(card(12.0).outer_margin(egui::Margin { left: 12.0, right: 12.0, top: 0.0, bottom: 12.0 })).show(ctx, |ui| { ui.horizontal(|ui| {
            if let Some(a) = self.active.clone() {
                let (r, _) = ui.allocate_exact_size(vec2(71.0, 40.0), Sense::hover());
                self.art(ui, &a, r);
                ui.label(name(&a));
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    if ui.button("Hentikan").clicked() { self.active = None; let _ = self.tx.send(Cmd::Stop); self.persist(); }
                    ui.colored_label(Color32::LIGHT_RED, &self.note);
                });
            } else {
                ui.label(RichText::new("Tidak ada wallpaper aktif").color(pal(self.light).4));
                ui.colored_label(Color32::LIGHT_RED, &self.note);
            }
        }); });
        egui::SidePanel::left("nav").exact_width(196.0).resizable(false).show_separator_line(false).frame(card(14.0).outer_margin(egui::Margin::same(12.0))).show(ctx, |ui| {
            ui.horizontal(|ui| {
                ui.add(egui::Image::new((self.logo.id(), vec2(36.0, 36.0))).rounding(8.0));
                ui.label(RichText::new("Kyodeks").size(22.0).strong());
            });
            ui.add_space(20.0);
            ui.spacing_mut().item_spacing.y = 4.0;
            for (p, t) in [(Page::Home, "Home"), (Page::Library, "Library"), (Page::Add, "Add"), (Page::Settings, "Pengaturan")] { self.nav(ui, p, t); }
        });
        egui::CentralPanel::default().frame(frame(Color32::TRANSPARENT, 24.0)).show(ctx, |ui| { egui::ScrollArea::vertical().auto_shrink(false).show(ui, |ui| match self.page {
            Page::Home => { self.hero(ui); ui.add_space(12.0); ui.label(RichText::new("Wallpaper Anda").size(20.0)); self.grid(ui); }
            Page::Library => {
                ui.label(RichText::new("Library").size(28.0));
                ui.horizontal(|ui| {
                    if ui.button("Pilih folder").clicked() {
                        if let Some(d) = rfd::FileDialog::new().pick_folder() { self.folder = Some(d.to_string_lossy().into_owned()); self.scan(); self.persist(); }
                    }
                    if self.folder.is_some() {
                        if ui.button("Muat ulang").clicked() { self.scan(); }
                        if ui.button("Lepas folder").clicked() { self.folder = None; self.scan(); self.persist(); }
                    }
                });
                if let Some(f) = &self.folder { ui.label(RichText::new(if self.scanning { format!("{f} (memindai...)") } else { format!("{f} ({} video)", self.found.len()) }).color(pal(self.light).4)); }
                ui.add(egui::TextEdit::singleline(&mut self.search).hint_text("Cari wallpaper").desired_width(320.0).margin(vec2(12.0, 8.0)));
                self.grid(ui);
            }
            Page::Add => {
                ui.label(RichText::new("Add").size(28.0));
                let (r, resp) = ui.allocate_exact_size(vec2(ui.available_width(), 260.0), Sense::click());
                let hot = resp.hovered() || resp.has_focus() || ui.input(|i| !i.raw.hovered_files.is_empty());
                ui.painter().rect_filled(r, 16.0, if hot { LAKE.gamma_multiply(0.25) } else { glass });
                ui.painter().rect_stroke(r, 16.0, Stroke::new(1.5_f32, if hot { LAKE } else { line }));
                ui.painter().text(r.center() - vec2(0.0, 14.0), Align2::CENTER_CENTER, "Seret video ke sini", FontId::proportional(22.0), ui.visuals().text_color());
                ui.painter().text(r.center() + vec2(0.0, 18.0), Align2::CENTER_CENTER, "atau klik untuk memilih file MP4, M4V, MOV, WMV", FontId::proportional(14.0), muted);
                if resp.clicked() {
                    if let Some(p) = rfd::FileDialog::new().add_filter("Video", &["mp4", "m4v", "mov", "wmv"]).pick_file() { self.add(p); }
                }
            }
            Page::Settings => {
                ui.label(RichText::new("Pengaturan").size(28.0));
                let mut changed = false;
                frame(glass, 20.0).rounding(14.0).stroke(Stroke::new(1.0, line)).show(ui, |ui| {
                    ui.set_width(ui.available_width().min(520.0));
                    changed |= ui.checkbox(&mut self.battery, "Jeda saat memakai baterai atau Battery Saver").changed();
                    changed |= ui.checkbox(&mut self.cover, "Jeda saat ada aplikasi maksimal atau layar penuh").changed();
                    changed |= ui.checkbox(&mut self.mute, "Tanpa suara").changed();
                    if ui.checkbox(&mut self.autostart, "Jalankan saat Windows mulai").changed() { self.autostart(); changed = true; }
                });
                ui.horizontal(|ui| {
                    ui.label("Tampilan");
                    for (v, t) in [(false, "Gelap"), (true, "Terang")] {
                        if ui.selectable_value(&mut self.light, v, t).changed() { theme(ui.ctx(), v); changed = true; }
                    }
                });
                ui.label(RichText::new("Menutup jendela menyembunyikan Kyodeks ke tray. Keluar lewat klik kanan ikon tray.").color(muted));
                if changed { self.apply_settings(); self.persist(); }
            }
        }); });
    }
}
