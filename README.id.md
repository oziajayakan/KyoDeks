<div align="center">

# 🌌 Kyodeks

**Wallpaper video untuk Windows**

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)

**[📥 Unduh Kyodeks.exe](https://github.com/oziajayakan/KyoDeks/releases/latest)**

![Kyodeks](ads/preview.gif)

</div>

## Fitur

- Video MP4, M4V, MOV, atau WMV milik Anda jadi wallpaper di belakang ikon desktop
- Library membaca satu folder beserta subfoldernya (3 tingkat)
- Jeda saat pakai baterai, Battery Saver, atau ada aplikasi maksimal maupun layar penuh
- Tanpa suara, mulai bersama Windows, system tray (**Buka** / **Jeda** / **Keluar**), tema gelap dan terang
- Satu file .exe portabel, offline, tanpa akun, tanpa iklan di dalam aplikasi

## Cara pakai

1. Unduh `Kyodeks.exe` dari Releases lalu jalankan. Jika SmartScreen muncul, pilih **More info → Run anyway** (aplikasi belum bertanda tangan digital).
2. Buka **Add** lalu seret video, atau buka **Library** dan pilih folder.
3. Klik video untuk memasangnya.
4. Menutup jendela hanya menutup jendela pengaturan. Proses latar (`Kyodeks.exe --engine`) tetap memutar wallpaper dan menampilkan ikon tray. Di menu tray, **Buka** membuka jendela, **Jeda** menjeda atau melanjutkan wallpaper (berubah menjadi **Lanjutkan** saat dijeda), dan **Keluar** menghentikan semuanya. Klik kiri ikon tray juga membuka jendela. Mulai bersama Windows langsung menjalankan proses latar tanpa membuka jendela.

## Persyaratan

Windows 10 atau 11. Wallpaper hanya tampil di monitor utama. Format paling aman MP4 (H.264 + AAC).

## Uninstall

Matikan mulai bersama Windows, keluar lewat tray, lalu hapus `Kyodeks.exe` dan, jika mau, `%APPDATA%\Kyodeks`.

## Build sendiri

Butuh Rust stable dan `windres` (MinGW-w64) atau `rc.exe` (Windows SDK).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

---

☕ [Dukung developer](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)
