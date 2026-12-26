<div align="center">

<img src="ads/logo.png" width="128" alt="Kyodeks logo">

# Kyodeks

Video live wallpaper for Windows, drawn behind your desktop icons.

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Latest release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)

[![Download Kyodeks.exe](https://img.shields.io/badge/Download-Kyodeks.exe-4A6CF7?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/oziajayakan/KyoDeks/releases/latest)

![Kyodeks preview](ads/preview.gif)

</div>

## Features

| Feature | Details |
| --- | --- |
| Local video wallpaper | Plays your own MP4, M4V, MOV, or WMV files behind desktop icons. |
| Folder library | Scans a chosen folder and its subfolders up to 3 levels deep. |
| Thumbnails and search | Extracts preview frames in the background and filters the library by name. |
| Smooth looping | One Media Foundation player jumps back to the start just before the video ends. |
| Pause on battery | Pauses on battery power, in Battery Saver, or when a maximized or full-screen app is in front. |
| Background engine and tray | Closing the window closes only the settings UI. The background engine keeps playing and lives in the tray with **Buka** (open), **Jeda** (pause/resume) and **Keluar** (quit). Optional start with Windows. |
| Mute and themes | Silent playback, dark and light themes, Indonesian interface. |
| One portable exe | No installer, no account, no network access; settings are stored in `%APPDATA%\Kyodeks`. |

## How to use

1. Download `Kyodeks.exe` from [Releases](https://github.com/oziajayakan/KyoDeks/releases/latest) and run it. If SmartScreen appears, choose **More info → Run anyway** (the app is not code-signed).
2. Open **Add** to drag in a video or pick a file, or open **Library** and choose a folder.
3. Click a video in the grid to set it as the wallpaper. Use **Hentikan** to stop it.
4. Closing the window closes the settings UI only; the background engine keeps the wallpaper and tray icon running. In the tray menu, **Buka** reopens the window, **Jeda** pauses or resumes the wallpaper (it changes to **Lanjutkan** while paused), and **Keluar** quits completely. Start with Windows launches the background engine without opening the window.

<details>
<summary>Technical details and build</summary>

### Requirements

- Windows 10 or 11 (x64). The wallpaper is shown on the primary monitor only.
- Media Foundation codecs for playback and thumbnails. MP4 (H.264 + AAC) is the safest choice.

### How it works

- UI: `eframe` / `egui` 0.29.
- Video: Windows Media Foundation `IMFPMediaPlayer`; thumbnails use `IMFSourceReader`.
- Tray: `tray-icon`. File dialogs: `rfd`.
- Background engine: `Kyodeks.exe --engine` owns the tray and video player; the UI writes `config.txt` and signals the engine through the named event `KyodeksConfigChanged`.
- Settings: `%APPDATA%\Kyodeks\config.txt`.
- Single instance: named mutexes for the UI and the engine; launching Kyodeks again brings the window back.
- Icon and manifest: compiled by `build.rs` with `windres` (MinGW-w64) or `rc.exe` (Windows SDK); `KYODEKS_WINDRES` can point to a specific compiler.

### Build from source

Requires stable Rust and a resource compiler (`windres` or `rc.exe`).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

Output: `target\release\Kyodeks.exe`.

### Uninstall

Turn off **Jalankan saat Windows mulai** in **Pengaturan**, choose **Keluar** from the tray, then delete `Kyodeks.exe` and, optionally, `%APPDATA%\Kyodeks`.

</details>

---

<sub>☕ [Support the developer on Saweria](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)</sub>
