<div align="center">

<img src="ads/logo.png" width="128" alt="Logotipo de Kyodeks">

# Kyodeks

Fondo de pantalla en video para Windows, dibujado detrás de los iconos del escritorio.

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Última versión](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)

[![Download Kyodeks.exe](https://img.shields.io/badge/Download-Kyodeks.exe-4A6CF7?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/oziajayakan/KyoDeks/releases/latest)

![Vista previa de Kyodeks](ads/preview.gif)

</div>

## Funciones

| Función | Detalles |
| --- | --- |
| Fondo de video local | Reproduce tus propios archivos MP4, M4V, MOV o WMV detrás de los iconos del escritorio. |
| Biblioteca de carpetas | Analiza una carpeta y sus subcarpetas hasta 3 niveles. |
| Miniaturas y búsqueda | Extrae fotogramas de vista previa en segundo plano y filtra la biblioteca por nombre. |
| Bucle fluido | Un solo reproductor de Media Foundation vuelve al inicio justo antes de que termine el video. |
| Pausa con batería | Se pausa con batería, en Ahorro de batería o cuando hay una app maximizada o en pantalla completa delante. |
| Motor en segundo plano y bandeja | Cerrar la ventana solo cierra la interfaz de ajustes. El motor en segundo plano sigue reproduciendo el fondo y permanece en la bandeja con **Buka** (abrir), **Jeda** (pausar/reanudar) y **Keluar** (salir). Inicio con Windows opcional. |
| Silencio y temas | Reproducción sin sonido, temas oscuro y claro, interfaz en indonesio. |
| Un solo exe portátil | Sin instalador, sin cuenta, sin acceso a la red; los ajustes se guardan en `%APPDATA%\Kyodeks`. |

## Cómo usar

1. Descarga `Kyodeks.exe` desde [Releases](https://github.com/oziajayakan/KyoDeks/releases/latest) y ejecútalo. Si aparece SmartScreen, elige **More info → Run anyway** (la app no está firmada).
2. Abre **Add** para arrastrar un video o elegir un archivo, o abre **Library** y elige una carpeta.
3. Haz clic en un video de la cuadrícula para ponerlo como fondo. Usa **Hentikan** para detenerlo.
4. Cerrar la ventana solo cierra la interfaz de ajustes; el motor en segundo plano mantiene el fondo y el icono de la bandeja. En el menú de la bandeja, **Buka** vuelve a abrir la ventana, **Jeda** pausa o reanuda el fondo (cambia a **Lanjutkan** mientras está en pausa) y **Keluar** cierra todo. Iniciar con Windows ejecuta directamente el motor en segundo plano, sin abrir la ventana.

<details>
<summary>Detalles técnicos y compilación</summary>

### Requisitos

- Windows 10 u 11 (x64). El fondo se muestra solo en el monitor principal.
- Códecs de Media Foundation para reproducción y miniaturas. La opción más segura es MP4 (H.264 + AAC).

### Cómo funciona

- Interfaz: `eframe` / `egui` 0.29.
- Video: Windows Media Foundation `IMFPMediaPlayer`; las miniaturas usan `IMFSourceReader`.
- Bandeja: `tray-icon`. Diálogos de archivo: `rfd`.
- Motor en segundo plano: `Kyodeks.exe --engine` controla la bandeja y el reproductor; la interfaz escribe `config.txt` y avisa al motor mediante el evento con nombre `KyodeksConfigChanged`.
- Ajustes: `%APPDATA%\Kyodeks\config.txt`.
- Instancia única: mutex con nombre para la interfaz y para el motor; al abrir Kyodeks de nuevo se recupera la ventana.
- Icono y manifiesto: `build.rs` los compila con `windres` (MinGW-w64) o `rc.exe` (Windows SDK); `KYODEKS_WINDRES` puede apuntar a un compilador concreto.

### Compilar desde el código

Requiere Rust estable y un compilador de recursos (`windres` o `rc.exe`).

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

Salida: `target\release\Kyodeks.exe`.

### Desinstalar

Desactiva **Jalankan saat Windows mulai** en **Pengaturan**, elige **Keluar** en la bandeja y luego borra `Kyodeks.exe` y, si quieres, `%APPDATA%\Kyodeks`.

</details>

---

<sub>☕ [Apoya al desarrollador en Saweria](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)</sub>
