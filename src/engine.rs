use tray_icon::{menu::{Menu, MenuEvent, MenuItem}, MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use std::{collections::VecDeque, io::{BufRead, BufReader, Write}, net::{SocketAddr, TcpListener, TcpStream}, path::{Path, PathBuf}, process::Command, sync::mpsc::{channel, Receiver, Sender, TryRecvError}, thread, time::{Duration, Instant}};
use windows::core::{w, HSTRING, PCWSTR, PROPVARIANT};
use windows::Win32::{Foundation::*, Graphics::Gdi::*, Media::MediaFoundation::*, System::{Com::*, Power::*, Threading::*}, UI::WindowsAndMessaging::*};

/// Port IPC lokal antara jendela pengaturan (GUI) dan proses latar `--engine`.
const IPC_PORT: u16 = 48627;

pub enum Cmd { Play(String), Stop, Settings { battery_pause: bool, cover_pause: bool, mute: bool } }

enum Msg {
    Cmd(Cmd),
    TogglePause,
    Shutdown(Sender<()>),
}

/// Folder di belakang ikon desktop: induk tempat jendela wallpaper ditempel.
unsafe fn desktop_parent() -> Option<HWND> {
    let progman = FindWindowW(w!("Progman"), None).ok()?;
    if FindWindowExW(progman, None, w!("SHELLDLL_DefView"), None).is_ok() {
        return Some(progman);
    }
    let mut top = HWND::default();
    loop {
        top = FindWindowExW(None, top, w!("WorkerW"), None).ok()?;
        if FindWindowExW(top, None, w!("SHELLDLL_DefView"), None).is_ok() {
            return FindWindowExW(None, top, w!("WorkerW"), None).ok();
        }
    }
}

/// Jendela di belakang ikon desktop (Windows 10 dan 11 24H2).
unsafe fn desktop_window() -> Option<Host> {
    let progman = FindWindowW(w!("Progman"), None).ok()?;
    SendMessageTimeoutW(progman, 0x052C, WPARAM(0xD), LPARAM(1), SMTO_NORMAL, 1000, None);
    let (w, h) = (GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN));
    let make = |parent: HWND, ex: WINDOW_EX_STYLE| CreateWindowExW(ex, w!("STATIC"), None, WS_CHILD | WS_VISIBLE, 0, 0, w, h, parent, None, None, None).ok();
    if let Ok(defview) = FindWindowExW(progman, None, w!("SHELLDLL_DefView"), None) {
        let win = make(progman, WS_EX_LAYERED)?;
        let _ = SetLayeredWindowAttributes(win, COLORREF(0), 255, LWA_ALPHA);
        let _ = SetWindowPos(win, defview, 0, 0, w, h, SWP_NOACTIVATE);
        return Some(Host { window: win, parent: progman, size: (w, h) });
    }
    let mut top = HWND::default();
    loop {
        top = FindWindowExW(None, top, w!("WorkerW"), None).ok()?;
        if FindWindowExW(top, None, w!("SHELLDLL_DefView"), None).is_ok() {
            let parent = FindWindowExW(None, top, w!("WorkerW"), None).ok()?;
            let win = make(parent, WINDOW_EX_STYLE(0))?;
            return Some(Host { window: win, parent, size: (w, h) });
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

/// Jendela host wallpaper yang sedang menempel di desktop beserta induk & ukurannya.
struct Host {
    window: HWND,
    parent: HWND,
    size: (i32, i32),
}

struct Playback {
    looper: Option<Looper>,
    host: Option<Host>,
    path: Option<String>,
    mute: bool,
    battery_pause: bool,
    cover_pause: bool,
    manual_pause: bool,
}

impl Playback {
    unsafe fn detach(&mut self) {
        if let Some(l) = self.looper.take() { l.shutdown(); }
        if let Some(h) = self.host.take() {
            let _ = DestroyWindow(h.window);
            let _ = InvalidateRect(None, None, true);
        }
    }

    unsafe fn attach(&mut self) {
        let Some(path) = self.path.clone() else { return };
        if let Some(host) = desktop_window() {
            let url = HSTRING::from(path);
            self.looper = Looper::new(&url, host.window, self.mute);
            self.host = Some(host);
        }
    }

    /// Pasang ulang wallpaper kalau jendela host hilang (Explorer restart)
    /// atau ukuran layar berubah.
    unsafe fn check_host(&mut self) {
        if self.path.is_none() { return; }
        let size = (GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN));
        let parent = desktop_parent();
        let stale = match &self.host {
            Some(h) => Some(h.parent) != parent || h.size != size || !IsWindow(h.window).as_bool(),
            None => true,
        };
        if !stale { return; }
        self.detach();
        if parent.is_some() { self.attach(); }
    }

    unsafe fn handle(&mut self, msg: Msg) -> bool {
        match msg {
            Msg::TogglePause => self.manual_pause = !self.manual_pause,
            Msg::Shutdown(ack) => {
                self.detach();
                let _ = ack.send(());
                return false;
            }
            Msg::Cmd(Cmd::Play(path)) => {
                self.path = Some(path);
                self.detach();
                self.attach();
            }
            Msg::Cmd(Cmd::Stop) => {
                self.path = None;
                self.detach();
            }
            Msg::Cmd(Cmd::Settings { battery_pause, cover_pause, mute }) => {
                self.battery_pause = battery_pause;
                self.cover_pause = cover_pause;
                if mute != self.mute {
                    self.mute = mute;
                    if let Some(l) = &self.looper { let _ = l.player.SetMute(mute); }
                }
            }
        }
        true
    }
}

fn config_path() -> PathBuf {
    PathBuf::from(std::env::var("APPDATA").unwrap_or_default()).join("Kyodeks").join("config.txt")
}

/// Baca setelan yang sama seperti GUI: jeda baterai, jeda layar penuh, mute, video aktif.
fn load_config() -> (bool, bool, bool, Option<String>) {
    let (mut battery, mut cover, mut mute, mut active) = (true, true, true, None);
    for line in std::fs::read_to_string(config_path()).unwrap_or_default().lines() {
        match line.split_once('=') {
            Some(("battery", x)) => battery = x == "true",
            Some(("cover", x)) => cover = x == "true",
            Some(("mute", x)) => mute = x == "true",
            Some(("active", p)) if !p.is_empty() => active = Some(p.to_string()),
            _ => {}
        }
    }
    (battery, cover, mute, active)
}

fn encode(cmd: &Cmd) -> String {
    match cmd {
        Cmd::Play(p) => format!("play\t{p}\n"),
        Cmd::Stop => "stop\n".into(),
        Cmd::Settings { battery_pause, cover_pause, mute } =>
            format!("settings\t{}\t{}\t{}\n", u8::from(*battery_pause), u8::from(*cover_pause), u8::from(*mute)),
    }
}

fn parse_cmd(line: &str) -> Option<Msg> {
    let line = line.trim_end_matches(['\r', '\n']);
    let mut parts = line.splitn(2, '\t');
    match parts.next()? {
        "play" => parts.next().filter(|p| !p.is_empty()).map(|p| Msg::Cmd(Cmd::Play(p.to_string()))),
        "stop" => Some(Msg::Cmd(Cmd::Stop)),
        "settings" => {
            let vals: Vec<&str> = parts.next()?.split('\t').collect();
            if vals.len() < 3 { return None; }
            Some(Msg::Cmd(Cmd::Settings { battery_pause: vals[0] == "1", cover_pause: vals[1] == "1", mute: vals[2] == "1" }))
        }
        "toggle_pause" => Some(Msg::TogglePause),
        _ => None,
    }
}

fn spawn_ipc(tx: Sender<Msg>) {
    thread::spawn(move || {
        let addr = SocketAddr::from(([127, 0, 0, 1], IPC_PORT));
        let Ok(listener) = TcpListener::bind(addr) else { return };
        for stream in listener.incoming().flatten() {
            let stream = stream;
            let _ = stream.set_read_timeout(Some(Duration::from_millis(500)));
            let mut line = String::new();
            if BufReader::new(stream).read_line(&mut line).is_ok() {
                if let Some(msg) = parse_cmd(&line) { let _ = tx.send(msg); }
            }
        }
    });
}

/// Klien IPC untuk GUI. Perintah dikirim dari thread terpisah dan dicoba ulang
/// supaya UI tidak pernah menunggu proses latar yang baru saja dijalankan.
pub fn client() -> Sender<Cmd> {
    let (tx, rx) = channel::<Cmd>();
    thread::spawn(move || {
        let addr = SocketAddr::from(([127, 0, 0, 1], IPC_PORT));
        let mut pending: VecDeque<String> = VecDeque::new();
        loop {
            if pending.is_empty() {
                match rx.recv() {
                    Ok(c) => pending.push_back(encode(&c)),
                    Err(_) => break,
                }
            }
            while let Ok(c) = rx.try_recv() { pending.push_back(encode(&c)); }
            while let Some(cmd) = pending.front() {
                match TcpStream::connect_timeout(&addr, Duration::from_millis(150)) {
                    Ok(mut s) => {
                        let _ = s.set_write_timeout(Some(Duration::from_millis(500)));
                        if s.write_all(cmd.as_bytes()).is_ok() { pending.pop_front(); } else { break; }
                    }
                    Err(_) => break,
                }
            }
            if !pending.is_empty() { thread::sleep(Duration::from_millis(100)); }
        }
    });
    tx
}

/// Jalankan proses latar kalau belum ada.
pub fn ensure_running() {
    let Ok(exe) = std::env::current_exe() else { return };
    let mut c = Command::new(exe);
    c.arg("--engine");
    {
        use std::os::windows::process::CommandExt;
        c.creation_flags(0x0800_0000); // CREATE_NO_WINDOW
    }
    let _ = c.spawn();
}

fn launch_gui() {
    if let Ok(exe) = std::env::current_exe() {
        let _ = Command::new(exe).spawn();
    }
}

fn tray_loop(tx: Sender<Msg>) {
    unsafe {
        let _ = CoInitializeEx(None, COINIT_APARTMENTTHREADED);
        let menu = Menu::new();
        let open = MenuItem::new("Buka Kyodeks", true, None);
        let pause = MenuItem::new("Jeda", true, None);
        let quit = MenuItem::new("Keluar", true, None);
        let _ = menu.append(&open);
        let _ = menu.append(&pause);
        let _ = menu.append(&quit);
        let icon = tray_icon::Icon::from_rgba(crate::LOGO.to_vec(), 128, 128).ok();
        let _tray = icon.and_then(|i| TrayIconBuilder::new().with_icon(i).with_tooltip("Kyodeks").with_menu(Box::new(menu)).with_menu_on_left_click(false).build().ok());
        // Timer lambat untuk membangunkan loop pesan agar event tray diproses.
        SetTimer(None, 0, 200, None);
        let mut paused = false;
        let mut msg = MSG::default();
        while GetMessageW(&mut msg, None, 0, 0).as_bool() {
            let _ = TranslateMessage(&msg);
            DispatchMessageW(&msg);
            let mut open_gui = false;
            while let Ok(ev) = TrayIconEvent::receiver().try_recv() {
                open_gui |= matches!(ev, TrayIconEvent::Click { button: MouseButton::Left, button_state: MouseButtonState::Up, .. });
            }
            let mut quit_now = false;
            while let Ok(ev) = MenuEvent::receiver().try_recv() {
                if ev.id == *open.id() {
                    open_gui = true;
                } else if ev.id == *pause.id() {
                    paused = !paused;
                    pause.set_text(if paused { "Lanjutkan" } else { "Jeda" });
                    let _ = tx.send(Msg::TogglePause);
                } else if ev.id == *quit.id() {
                    quit_now = true;
                }
            }
            if open_gui { launch_gui(); }
            if quit_now {
                let (ack_tx, ack_rx) = channel();
                let _ = tx.send(Msg::Shutdown(ack_tx));
                let _ = ack_rx.recv_timeout(Duration::from_millis(1500));
                drop(_tray);
                std::process::exit(0);
            }
        }
    }
}

fn video_loop(rx: Receiver<Msg>) {
    unsafe {
        let _ = CoInitializeEx(None, COINIT_APARTMENTTHREADED);
        let (battery_pause, cover_pause, mute, active) = load_config();
        let mut playback = Playback { looper: None, host: None, path: None, mute, battery_pause, cover_pause, manual_pause: false };
        if let Some(p) = active {
            if Path::new(&p).exists() {
                playback.path = Some(p);
                playback.attach();
            }
        }
        let mut pause = false;
        let mut last_check = Instant::now() - Duration::from_secs(1);
        let mut last_host = Instant::now() - Duration::from_secs(1);
        let mut pending: Option<Msg> = None;
        let mut msg = MSG::default();
        loop {
            while PeekMessageW(&mut msg, None, 0, 0, PM_REMOVE).as_bool() {
                let _ = TranslateMessage(&msg);
                DispatchMessageW(&msg);
            }
            if let Some(m) = pending.take() {
                if !playback.handle(m) { break; }
            }
            let mut running = true;
            loop {
                match rx.try_recv() {
                    Ok(m) => if !playback.handle(m) { running = false; break; },
                    Err(TryRecvError::Empty) => break,
                    Err(TryRecvError::Disconnected) => { running = false; break; }
                }
            }
            if !running { break; }
            if last_check.elapsed() >= Duration::from_millis(250) {
                last_check = Instant::now();
                let mut power = SYSTEM_POWER_STATUS::default();
                let _ = GetSystemPowerStatus(&mut power);
                let saver = power.SystemStatusFlag == 1;
                pause = playback.manual_pause || (playback.battery_pause && (power.ACLineStatus == 0 || saver)) || (playback.cover_pause && covered());
            }
            if last_host.elapsed() >= Duration::from_millis(500) {
                last_host = Instant::now();
                playback.check_host();
            }
            if let Some(l) = playback.looper.as_mut() {
                l.tick(pause, playback.mute);
            }
            match rx.recv_timeout(Duration::from_millis(10)) {
                Ok(m) => pending = Some(m),
                Err(std::sync::mpsc::RecvTimeoutError::Timeout) => {}
                Err(std::sync::mpsc::RecvTimeoutError::Disconnected) => break,
            }
        }
    }
}

/// Proses latar `--engine`: pemilik tray + pemutar video, tanpa jendela GUI.
pub fn run_engine() {
    unsafe {
        let Ok(_guard) = CreateMutexW(None, false, w!("KyodeksEngine")) else { return };
        if GetLastError() == ERROR_ALREADY_EXISTS { return; }
        let (tx, rx) = channel::<Msg>();
        spawn_ipc(tx.clone());
        thread::spawn(move || tray_loop(tx));
        video_loop(rx);
    }
}
