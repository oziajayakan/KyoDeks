<div align="center">

<img src="ads/logo.png" width="128" alt="Logo Kyodeks">

# Kyodeks

Wallpaper video untuk Windows, diputar di belakang ikon desktop.

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Rilis terbaru](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)

[![Download Kyodeks.exe](https://img.shields.io/badge/Download-Kyodeks.exe-4A6CF7?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/oziajayakan/KyoDeks/releases/latest)

![Pratinjau Kyodeks](ads/preview.gif)

</div>

## Fitur

| Fitur | Keterangan |
| --- | --- |
| Wallpaper video lokal | Memutar file MP4, M4V, MOV, atau WMV milik Anda di belakang ikon desktop. |
| Library folder | Memindai folder pilihan beserta subfoldernya hingga 3 tingkat. |
| Thumbnail dan pencarian | Mengambil frame pratinjau di latar belakang dan menyaring library berdasarkan nama. |
| Looping mulus | Satu pemutar Media Foundation melompat kembali ke awal tepat sebelum video habis. |
| Jeda saat baterai | Berhenti saat memakai baterai, Battery Saver, atau ada aplikasi maksimal/layar penuh di depan. |
| Proses latar dan tray | Menutup jendela hanya menutup UI pengaturan. Proses latar tetap memutar wallpaper dan tinggal di tray dengan **Buka** (buka), **Jeda** (jeda/lanjut), dan **Keluar** (keluar). Opsional mulai bersama Windows. |
| Tanpa suara dan tema | Pemutaran senyap, tema gelap dan terang, antarmuka Bahasa Indonesia. |
| Satu exe portabel | Tanpa installer, tanpa akun, tanpa akses jaringan; pengaturan disimpan di `%APPDATA%\Kyodeks`. |

## Cara pakai

1. Unduh `Kyodeks.exe` dari [Releases](https://github.com/oziajayakan/KyoDeks/releases/latest) lalu jalankan. Jika SmartScreen muncul, pilih **More info → Run anyway** (aplikasi belum ditandatangani secara digital).
2. Buka **Add** untuk menyeret video atau memilih file, atau buka **Library** lalu pilih folder.
3. Klik video di grid untuk memasangnya sebagai wallpaper. Pakai **Hentikan** untuk menghentikannya.
4. Menutup jendela hanya menutup UI pengaturan; proses latar tetap memutar wallpaper dan menampilkan ikon tray. Di menu tray, **Buka** membuka jendela lagi, **Jeda** menjeda atau melanjutkan wallpaper (berubah menjadi **Lanjutkan** saat dijeda), dan **Keluar** menghentikan semuanya. Mulai bersama Windows langsung menjalankan proses latar tanpa membuka jendela.

<details>
<summary>Detail teknis dan cara build</summary>

### Persyaratan

- Windows 10 atau 11 (x64). Wallpaper hanya tampil di monitor utama.
- Codec Media Foundation untuk pemutaran dan thumbnail. MP4 (H.264 + AAC) adalah pilihan paling aman.

### Cara kerja

- UI: `eframe` / `egui` 0.29.
- Video: Windows Media Foundation `IMFPMediaPlayer`; thumbnail memakai `IMFSourceReader`.
- Tray: `tray-icon`. Dialog file: `rfd`.
- Proses latar: `Kyodeks.exe --engine` memiliki tray dan pemutar video; UI menulis `config.txt` lalu memberi sinyal ke engine lewat named event `KyodeksConfigChanged`.
- Pengaturan: `%APPDATA%\Kyodeks\config.txt`.
- Satu instance: named mutex untuk UI dan engine; menjalankan Kyodeks lagi memunculkan kembali jendelanya.
- Ikon dan manifest: dikompilasi oleh `build.rs` dengan `windres` (MinGW-w64) atau `rc.exe` (Windows SDK); `KYODEKS_WINDRES` bisa diarahkan ke compiler tertentu.

### Build sendiri

Butuh Rust stable dan resource compiler (`windres` atau `rc.exe`).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

Hasil: `target\release\Kyodeks.exe`.

### Uninstall

Matikan **Jalankan saat Windows mulai** di **Pengaturan**, pilih **Keluar** dari tray, lalu hapus `Kyodeks.exe` dan, jika mau, `%APPDATA%\Kyodeks`.

</details>

---

<sub>☕ [Dukung developer di Saweria](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)</sub>
