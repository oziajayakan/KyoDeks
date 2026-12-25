<div align="center">

# 🌌 KYODEKS — LIVE WALLPAPER UNTUK WINDOWS

### *Hidupkan desktopmu dengan wallpaper video lokal — mulus, ringan, dan bebas iklan di dalam aplikasi.*

[![Platform](https://img.shields.io/badge/OS-Windows%2010%20%2F%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](#-cara-pasang--pake)
[![Mode](https://img.shields.io/badge/Mode-100%25%20Offline%20%7C%20Tanpa%20Iklan-4A6CF7?style=for-the-badge)](#-fitur-utama)
[![Build](https://img.shields.io/badge/Build-Rust%20Native%20%7C%20Media%20Foundation-7B5CFF?style=for-the-badge&logo=rust&logoColor=white)](#-build-sendiri-opsional)
[![Video](https://img.shields.io/badge/Video-MP4%20%2F%20M4V%20%2F%20MOV%20%2F%20WMV-22C55E?style=for-the-badge)](#-format-yang-didukung)
[![Saweria](https://img.shields.io/badge/Saweria-Traktir%20Kopi-E3A008?style=for-the-badge&logo=coffee&logoColor=black)](https://saweria.co/kyokundesu)

<br/>

**[📥 Download Kyodeks.exe](https://github.com/oziajayakan/KyoDeks/raw/main/Kyodeks.exe)** • **[🎬 Tonton Demo](https://drive.google.com/file/d/1Tb-vXCyeHgzJo0gIrZRGT9JQGyvUcqib/view?usp=sharing)** • **[☕ Saweria](https://saweria.co/kyokundesu)**

</div>

**[Demo](#-demo)** · **[Fitur](#-fitur-utama)** · **[Cara Pakai](#-cara-pasang--pake)** · **[Uninstall](#-uninstall)** · **[Build](#-build-sendiri-opsional)**

---

## 🎬 Demo

<div align="center">

[![Preview Kyodeks — 30 detik](ads/preview.gif)](https://drive.google.com/file/d/1Tb-vXCyeHgzJo0gIrZRGT9JQGyvUcqib/view?usp=sharing)

**[▶️ Tonton versi lengkap dengan suara (Google Drive)](https://drive.google.com/file/d/1Tb-vXCyeHgzJo0gIrZRGT9JQGyvUcqib/view?usp=sharing)**

</div>

GIF di atas tanpa suara. Klik untuk menonton video promo versi **1080p dengan audio**, yang dibuat dari footage wallpaper asli dan mockup UI Kyodeks.

---

## ✨ Apaan ini?

**Kyodeks** adalah aplikasi desktop Windows yang bikin video favoritmu jadi **wallpaper hidup** di belakang ikon-ikon desktop. Dibangun native pakai **Rust + Windows Media Foundation** — tanpa Electron, tanpa installer, tanpa iklan, dan semua file tetap di komputermu.

- **1 file `.exe` mandiri (±3,4 MB).** Tinggal jalanin, nggak perlu install runtime tambahan.
- **100% lokal & offline.** Video diputar langsung dari file di komputermu; nggak ada upload, streaming, atau akun.
- **Looping mulus tanpa kedip.** Cuma pakai satu pemutar video; sebelum frame terakhir habis, video dilompatin balik ke awal, jadi transisi ulangnya nggak bikin wallpaper restart atau nge-flash hitam.
- **Ringan di desktop.** Jalan di belakang layar dan bisa dijeda otomatis pas kamu lagi fokus kerja atau main game.

---

## ⚡ Fitur Utama

- **🎞️ Wallpaper Video Lokal**
  - Pakai file video milikmu sendiri: **MP4, M4V, MOV, atau WMV**.
  - Tambah satu per satu lewat tab **Add** (bisa juga seret file ke jendela aplikasi), atau tunjuk satu folder di **Library** — subfoldernya ikut discan otomatis.
- **🔁 Looping Mulus**
  - Video diputar terus-menerus dengan satu pemutar Media Foundation.
  - Mendekati akhir video, posisi dilompatkan ke awal saat masih berjalan, lalu ada fallback yang otomatis mencoba lagi kalau pemutar sempat berhenti.
  - Hasilnya: transisi ulang lebih nyambung dan pemakaian memori nggak membengkak karena nggak bikin decoder kedua.
- **🗂️ Koleksi Pribadi**
  - Grid wallpaper dengan **thumbnail asli**, pencarian cepat, dan penanda wallpaper yang lagi aktif.
  - Ganti wallpaper cukup **sekali klik**.
- **🔋 Hemat Baterai**
  - Wallpaper otomatis dijeda saat laptop **pakai baterai** atau **Battery Saver** aktif.
  - Begitu colokan masuk lagi, wallpaper lanjut sendiri.
- **🖥️ Jeda di Layar Penuh**
  - Otomatis berhenti kalau ada aplikasi yang **maximized** atau **fullscreen** — enak buat main game atau nonton.
  - Langsung jalan lagi begitu kamu balik ke desktop.
- **🔇 Mode Senyap**
  - Wallpaper bisa diputar **tanpa suara**, jadi nggak bakal tabrakan sama audio game, musik, atau meeting.
- **🚀 Mulai Otomatis saat Windows Nyala**
  - Didaftarkan ke startup Windows dan langsung masuk ke **system tray**.
  - Nggak pakai UAC, nggak ada pop-up izin aneh-aneh.
- **🎨 Tampilan Modern**
  - UI Bahasa Indonesia dengan tema **Gelap / Terang**, panel kaca, dan aksen biru-violet khas Kyodeks.
- **📦 System Tray**
  - Nutup jendela nggak bikin aplikasi mati — Kyodeks sembunyi ke tray.
  - Klik ikon tray buat buka lagi, atau klik kanan → **Keluar** buat benar-benar menutup.

---

## 🎞️ Format yang Didukung

| Jenis | Ekstensi | Catatan |
| :--- | :--- | :--- |
| **Video wallpaper** | `.mp4`, `.m4v`, `.mov`, `.wmv` | Diputar lewat Media Foundation bawaan Windows |
| **Sumber** | File tunggal atau folder | Folder discan sampai 3 level subfolder |
| **Thumbnail** | Otomatis | Dibuat di background, jadi UI nggak nge-hang |
| **Suara** | On / Off | Default: tanpa suara |
| **Monitor** | Layar utama | Wallpaper hanya tampil di monitor utama |

> Video dengan codec yang nggak didukung Media Foundation Windows mungkin nggak bisa diputar. Kalau ragu, paling aman pakai **MP4 (H.264 + AAC)**.

---

## ⚙️ Pengaturan

| Opsi | Fungsi |
| :--- | :--- |
| **Jeda saat memakai baterai atau Battery Saver** | Wallpaper berhenti sementara biar baterai lebih awet. |
| **Jeda saat ada aplikasi maksimal atau layar penuh** | Wallpaper berhenti saat kamu main game atau nonton fullscreen. |
| **Tanpa suara** | Mute audio video wallpaper. |
| **Jalankan saat Windows mulai** | Otomatis aktif ke system tray waktu login Windows. |
| **Tampilan: Gelap / Terang** | Ganti tema aplikasi. |

---

## 🛠 Cara Pasang & Pake

### 1. Download & Jalankan
- Ambil [`Kyodeks.exe`](https://github.com/oziajayakan/KyoDeks/raw/main/Kyodeks.exe) (±3,4 MB).
- Klik dua kali buat jalanin — **nggak perlu installer**.
- Kalau Windows SmartScreen muncul, pilih **More info → Run anyway** (aplikasi ini nggak ditandatangani secara digital).

### 2. Tambah Wallpaper
- Buka tab **Add** → seret video ke jendela, atau klik untuk memilih file.
- Buka tab **Library** → pilih folder yang isinya video wallpaper.
- Klik salah satu video di grid → wallpaper langsung aktif dan tersimpan otomatis.
- Tombol **Hentikan** di bar bawah mematikan wallpaper. Tombol **Hapus** (muncul saat kursor di atas video) membuang video yang ditambahkan manual dari daftar, tanpa menghapus filenya.

### 3. Atur Sesuai Selera
- Buka tab **Pengaturan** buat ngatur jeda baterai, jeda layar penuh, mute, autostart, dan tema.
- Aktifkan **Jalankan saat Windows mulai** kalau mau Kyodeks langsung hidup tiap kali login.

### 4. Tutup atau Keluar
- Klik tombol tutup jendela → Kyodeks pindah ke **system tray**, wallpaper tetap jalan.
- Klik ikon tray buat buka jendela lagi.
- Klik kanan ikon tray → **Keluar** buat menghentikan Kyodeks sepenuhnya.

---

## 🧹 Uninstall

1. Matikan **Jalankan saat Windows mulai** di tab **Pengaturan**.
2. Klik kanan ikon tray → **Keluar**.
3. Hapus `Kyodeks.exe`.
4. Opsional: hapus folder `%APPDATA%\Kyodeks` (berisi pengaturan dan daftar video).

> Kalau `Kyodeks.exe` dipindahkan, matikan lalu nyalakan lagi opsi autostart supaya Windows memakai lokasi yang baru.

---

## 🔨 Build Sendiri (Opsional)

Butuh **Rust (stable)** dan resource compiler: `x86_64-w64-mingw32-windres` (MinGW-w64) **atau** `rc.exe` dari Windows SDK. `build.rs` bakal otomatis nyari salah satunya (bisa juga dipaksa lewat env `KYODEKS_WINDRES`).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

Hasilnya ada di:

```text
target\release\Kyodeks.exe
```

Mau jalanin langsung tanpa build manual?

```bash
cargo run --release
```

---

## 🧱 Teknologi

| Bagian | Dipakai |
| :--- | :--- |
| **Bahasa** | Rust 2021 |
| **UI** | `eframe` / `egui` 0.29 |
| **Pemutar video** | Windows Media Foundation (`IMFPMediaPlayer`) |
| **System tray** | `tray-icon` |
| **File dialog** | `rfd` |
| **Build resource** | `windres` / Windows SDK `rc.exe` |

---

## ☕ Support Developer

Kalau Kyodeks ngebantu bikin desktopmu lebih hidup, traktir kopi di sini:

<div align="center">

[![Dukung kyoajh](https://img.shields.io/badge/Saweria-Dukung%20kyoajh-E3A008?style=for-the-badge&logo=coffee&logoColor=black)](https://saweria.co/kyokundesu)

</div>
<div align="center">👆👆👆👆👆</div>

---

<div align="center">
  <sub>Created by <a href="https://github.com/oziajayakan">@oziajayakan</a></sub>
</div>
