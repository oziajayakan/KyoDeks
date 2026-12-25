use tray_icon::{menu::{Menu, MenuEvent, MenuItem}, MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use std::sync::mpsc::Receiver;
use std::time::{Duration, Instant};
use windows::core::{w, HSTRING, PCWSTR, PROPVARIANT};
use windows::Win32::{Foundation::*, Graphics::Gdi::*, Media::MediaFoundation::*, System::{Com::*, Power::*}, UI::WindowsAndMessaging::*};

pub enum Cmd { Play(String), Stop, Settings { battery_pause: bool, cover_pause: bool, mute: bool } }

/// Jendela di belakang ikon desktop (Windows 10 dan 11 24H2).
unsafe fn desktop_window() -> Option<HWND> {
    let progman = FindWindowW(w!("Progman"), None).ok()?;
    SendMessageTimeoutW(progman, 0x052C, WPARAM(0xD), LPARAM(1), SMTO_NORMAL, 1000, None);
    let (w, h) = (GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN));
    let make = |parent: HWND, ex: WINDOW_EX_STYLE| CreateWindowExW(ex, w!("STATIC"), None, WS_CHILD | WS_VISIBLE, 0, 0, w, h, parent, None, None, None).ok();
    if let Ok(defview) = FindWindowExW(progman, None, w!("SHELLDLL_DefView"), None) {
        let win = make(progman, WS_EX_LAYERED)?;
        let _ = SetLayeredWindowAttributes(win, COLORREF(0), 255, LWA_ALPHA);
        let _ = SetWindowPos(win, defview, 0, 0, w, h, SWP_NOACTIVATE);
        return Some(win);
    }
    let mut top = HWND::default();
    loop {
        top = FindWindowExW(None, top, w!("WorkerW"), None).ok()?;
        if FindWindowExW(top, None, w!("SHELLDLL_DefView"), None).is_ok() {
            return make(FindWindowExW(None, top, w!("WorkerW"), None).ok()?, WINDOW_EX_STYLE(0));
        }
    }
}

/// Ada aplikasi maksimal atau layar penuh di depan?
unsafe fn covered() -> bool {
    let fg = GetForegroundWindow();
    let mut class = [0u16; 64];
    let n = GetClassNameW(fg, &mut class) as usize;
    let class = String::from_utf16_lossy(&class[..n]);
    if fg.is_invalid() || class == "Progman" || class == "WorkerW" { return false; }
    let mut r = RECT::default();
    let _ = GetWindowRect(fg, &mut r);
    IsZoomed(fg).as_bool() || (r.right - r.left >= GetSystemMetrics(SM_CXSCREEN) && r.bottom - r.top >= GetSystemMetrics(SM_CYSCREEN))
}

/// Jendela kecil tempat satu pemutar menggambar video.
unsafe fn video_window(parent: HWND) -> Option<HWND> {
    let (w, h) = (GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN));
    CreateWindowExW(WINDOW_EX_STYLE(0), w!("STATIC"), None, WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS, 0, 0, w, h, parent, None, None, None).ok()
}

unsafe fn make_player(url: &HSTRING, hwnd: HWND) -> Option<IMFPMediaPlayer> {
    let mut p = None;
    MFPCreateMediaPlayer(PCWSTR(url.as_ptr()), false, MFP_OPTION_NONE, None, hwnd, Some(&mut p)).ok()?;
    p
}

fn secs(pv: &PROPVARIANT) -> Option<f64> {
    i64::try_from(pv).ok().map(|v| v as f64 / 10_000_000.0)
}

unsafe fn position(p: &IMFPMediaPlayer) -> Option<f64> {
    let pv = p.GetPosition(&MFP_POSITIONTYPE_100NS).ok()?;
    secs(&pv)
}

unsafe fn duration(p: &IMFPMediaPlayer) -> Option<f64> {
    let pv = p.GetDuration(&MFP_POSITIONTYPE_100NS).ok()?;
    let d = secs(&pv)?;
    (d > 0.0).then_some(d)
}

unsafe fn seek_start(p: &IMFPMediaPlayer) {
    let zero = PROPVARIANT::from(0i64);
    let _ = p.SetPosition(&MFP_POSITIONTYPE_100NS, &zero);
}

/// Satu pemutar video, diputar ulang dengan lompat kembali ke awal tepat
/// sebelum video habis supaya dekoder tetap hidup dan memori tidak berlipat.
struct Looper {
    player: IMFPMediaPlayer,
    paused: bool,    // dijeda karena baterai / tertutup jendela lain
    looping: bool,   // baru saja melompat ke awal, tunggu posisi terbarui
    loop_at: Instant,
    retry_at: Instant, // jadwal coba ulang kalau pemutar sempat berhenti
}

impl Looper {
    unsafe fn new(url: &HSTRING, host: HWND, mute: bool) -> Option<Self> {
        let hwnd = video_window(host)?;
        let _ = SetWindowPos(hwnd, HWND_TOP, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
        let player = make_player(url, hwnd)?;
        let _ = player.SetMute(mute);
        player.Play().ok()?;
        Some(Self { player, paused: false, looping: false, loop_at: Instant::now(), retry_at: Instant::now() + Duration::from_millis(300) })
    }

    unsafe fn restart(&mut self, mute: bool) {
        seek_start(&self.player);
        let _ = self.player.SetMute(mute);
        let _ = self.player.Play();
        self.looping = true;
        self.loop_at = Instant::now();
        self.retry_at = Instant::now() + Duration::from_millis(200);
    }

    unsafe fn tick(&mut self, pause: bool, mute: bool) {
        if pause {
            match self.player.GetState() {
                Ok(st) if st == MFP_MEDIAPLAYER_STATE_PLAYING => {
                    if !self.paused {
                        let _ = self.player.Pause();
                        self.paused = true;
                    }
                }
                Ok(st) if st == MFP_MEDIAPLAYER_STATE_PAUSED => self.paused = true,
                _ => {}
            }
            return;
        }
        let Ok(st) = self.player.GetState() else { return };
        if self.paused {
            match st {
                MFP_MEDIAPLAYER_STATE_PAUSED => {
                    self.paused = false;
                    self.looping = false;
                    let _ = self.player.Play();
                }
                MFP_MEDIAPLAYER_STATE_PLAYING => self.paused = false,
                MFP_MEDIAPLAYER_STATE_STOPPED => {
                    self.paused = false;
                    self.restart(mute);
                }
                _ => {
                    // Status lain (mis. pipeline belum siap): paksa mulai lagi.
                    self.paused = false;
                    self.looping = false;
                    let _ = self.player.Play();
                }
            }
            return;
        }
        if st == MFP_MEDIAPLAYER_STATE_PLAYING {
            if self.looping {
                // Beri waktu seek diproses supaya posisi lama tidak memicu seek ulang.
                if self.loop_at.elapsed() < Duration::from_millis(250) { return; }
                self.looping = false;
            }
            if let (Some(d), Some(p)) = (duration(&self.player), position(&self.player)) {
                // Lompat ke awal sedikit sebelum akhir supaya tidak ada frame gelap/jeda.
                if d > 0.5 && p >= d - 0.04 {
                    seek_start(&self.player);
                    let _ = self.player.SetMute(mute);
                    self.looping = true;
                    self.loop_at = Instant::now();
                }
            }
        } else if st == MFP_MEDIAPLAYER_STATE_STOPPED {
            // Video sempat habis (mis. seek terlewat): coba mulai lagi berkala.
            if Instant::now() >= self.retry_at {
                self.restart(mute);
            }
        }
    }

    unsafe fn shutdown(self) {
        let _ = self.player.Shutdown();
    }
}

const TICK_MS: u32 = 10;

pub fn run(rx: Receiver<Cmd>, app: isize) {
    unsafe {
        let _ = CoInitializeEx(None, COINIT_APARTMENTTHREADED);
        let mut looper: Option<Looper> = None;
        let mut loop_timer: usize = 0;
        let mut window: Option<HWND> = None;
        let (mut battery_pause, mut cover_pause, mut mute) = (true, true, true);
        let mut pause = false;
        let mut last_check = Instant::now() - Duration::from_secs(1);
        let menu = Menu::new();
        let (open, quit) = (MenuItem::new("Buka Kyodeks", true, None), MenuItem::new("Keluar", true, None));
        let _ = menu.append(&open); let _ = menu.append(&quit);
        let icon = tray_icon::Icon::from_rgba(crate::LOGO.to_vec(), 128, 128).ok();
        let _tray = icon.and_then(|i| TrayIconBuilder::new().with_icon(i).with_tooltip("Kyodeks").with_menu(Box::new(menu)).with_menu_on_left_click(false).build().ok());
        // Timer lambat untuk membangunkan loop pesan agar perintah dari UI diproses.
        SetTimer(None, 0, 1000, None);
        let mut msg = MSG::default();
        while GetMessageW(&mut msg, None, 0, 0).as_bool() {
            let _ = TranslateMessage(&msg);
            DispatchMessageW(&msg);
            let mut show = false;
            while let Ok(ev) = TrayIconEvent::receiver().try_recv() {
                show |= matches!(ev, TrayIconEvent::Click { button: MouseButton::Left, button_state: MouseButtonState::Up, .. });
            }
            while let Ok(ev) = MenuEvent::receiver().try_recv() {
                show |= ev.id == *open.id();
                if ev.id == *quit.id() {
                    if let Some(l) = looper.take() { l.shutdown(); }
                    if let Some(h) = window { let _ = DestroyWindow(h); let _ = InvalidateRect(None, None, true); }
                    drop(_tray); std::process::exit(0);
                }
            }
            if show { let h = HWND(app as *mut _); let _ = ShowWindow(h, SW_SHOW); let _ = ShowWindow(h, SW_RESTORE); let _ = SetForegroundWindow(h); }
            while let Ok(cmd) = rx.try_recv() {
                if !matches!(cmd, Cmd::Settings { .. }) {
                    if let Some(l) = looper.take() { l.shutdown(); }
                    if loop_timer != 0 { let _ = KillTimer(None, loop_timer); loop_timer = 0; }
                    if let Some(h) = window.take() { let _ = DestroyWindow(h); let _ = InvalidateRect(None, None, true); }
                }
                match cmd {
                    Cmd::Play(path) => {
                        window = desktop_window();
                        if let Some(h) = window {
                            let url = HSTRING::from(path);
                            looper = Looper::new(&url, h, mute);
                            if looper.is_some() { loop_timer = SetTimer(None, 0, TICK_MS, None); }
                        }
                    }
                    Cmd::Stop => {}
                    Cmd::Settings { battery_pause: b, cover_pause: c, mute: m } => {
                        if m != mute {
                            mute = m;
                            if let Some(l) = &looper {
                                let _ = l.player.SetMute(mute);
                            }
                        }
                        (battery_pause, cover_pause) = (b, c);
                    }
                }
            }
            if msg.message != WM_TIMER || loop_timer == 0 || msg.wParam.0 != loop_timer { continue; }
            if last_check.elapsed() >= Duration::from_millis(250) {
                last_check = Instant::now();
                let mut power = SYSTEM_POWER_STATUS::default();
                let _ = GetSystemPowerStatus(&mut power);
                let saver = power.SystemStatusFlag == 1;
                pause = (battery_pause && (power.ACLineStatus == 0 || saver)) || (cover_pause && covered());
            }
            if let Some(l) = looper.as_mut() {
                l.tick(pause, mute);
            }
        }
    }
}
