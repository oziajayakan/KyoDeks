<div align="center">

# 🌌 Kyodeks

**Fondo de pantalla en video para Windows**

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)

**[📥 Descargar Kyodeks.exe](https://github.com/oziajayakan/KyoDeks/releases/latest)**

![Kyodeks](ads/preview.gif)

</div>

## Funciones

- Usa tus videos MP4, M4V, MOV o WMV como fondo detrás de los iconos
- La biblioteca lee una carpeta completa y sus subcarpetas (3 niveles)
- Se pausa con batería, en Ahorro de batería o con una app maximizada o en pantalla completa
- Silencio, inicio con Windows, bandeja del sistema (**Buka** / **Jeda** / **Keluar**), temas oscuro y claro
- Un solo .exe portátil, sin conexión, sin cuenta y sin anuncios en la app

## Cómo usar

1. Descarga `Kyodeks.exe` desde Releases y ejecútalo. Si aparece SmartScreen, elige **More info → Run anyway** (la app no está firmada).
2. En **Add** arrastra un video, o en **Library** elige una carpeta.
3. Haz clic en un video para ponerlo de fondo.
4. Cerrar la ventana solo cierra la ventana de ajustes. Un motor en segundo plano (`Kyodeks.exe --engine`) mantiene el fondo y el icono de la bandeja en ejecución. En el menú de la bandeja, **Buka** abre la ventana, **Jeda** pausa o reanuda el fondo (cambia a **Lanjutkan** mientras está en pausa) y **Keluar** cierra todo. Hacer clic izquierdo en el icono de la bandeja también abre la ventana. Iniciar con Windows ejecuta directamente el motor en segundo plano, sin abrir la ventana.

> La interfaz está en indonesio: Add = añadir, Library = biblioteca, Pengaturan = ajustes, Buka = abrir, Jeda = pausar, Lanjutkan = reanudar, Keluar = salir.

## Requisitos

Windows 10 u 11. El fondo se muestra solo en el monitor principal. Lo más seguro es MP4 (H.264 + AAC).

## Desinstalar

Desactiva el inicio con Windows, sal desde la bandeja y borra `Kyodeks.exe` y, si quieres, `%APPDATA%\Kyodeks`.

## Compilar desde el código

Requiere Rust estable y `windres` (MinGW-w64) o `rc.exe` (Windows SDK).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

---

☕ [Apoya al desarrollador](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)
