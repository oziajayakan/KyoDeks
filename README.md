<div align="center">

# 🌌 Kyodeks

**Live video wallpaper for Windows**

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)

**[📥 Download Kyodeks.exe](https://github.com/oziajayakan/KyoDeks/releases/latest)**

![Kyodeks](ads/preview.gif)

</div>

## Features

- Use your own MP4, M4V, MOV or WMV files as a wallpaper behind desktop icons
- Library reads a whole folder, including subfolders (3 levels)
- Pauses on battery, in Battery Saver, or when an app is maximized or full screen
- Mute, start with Windows, system tray (**Buka** / **Jeda** / **Keluar**), dark and light themes
- One portable .exe, offline, no account, no ads inside the app

## How to use

1. Download `Kyodeks.exe` from Releases and run it. If SmartScreen appears, choose **More info → Run anyway** (the app is not code signed).
2. Open **Add** and drop a video, or open **Library** and pick a folder.
3. Click a video to set it as your wallpaper.
4. Closing the window only closes the settings window. A background engine (`Kyodeks.exe --engine`) keeps the wallpaper and tray icon running. In the tray menu, **Buka** opens the window, **Jeda** pauses or resumes the wallpaper (it changes to **Lanjutkan** while paused), and **Keluar** quits completely. Left-clicking the tray icon also opens the window. Start with Windows launches the background engine directly, without opening the window.

> The app interface is in Indonesian: Add = add video, Library = your videos, Pengaturan = settings, Buka = open, Jeda = pause, Lanjutkan = resume, Keluar = quit.

## Requirements

Windows 10 or 11. The wallpaper shows on the primary monitor only. MP4 (H.264 + AAC) is the safest format.

## Uninstall

Turn off start with Windows, quit from the tray, then delete `Kyodeks.exe` and, optionally, `%APPDATA%\Kyodeks`.

## Build from source

Requires stable Rust and `windres` (MinGW-w64) or `rc.exe` (Windows SDK).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

---

☕ [Support the developer](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)
