<div align="center">

<img src="ads/logo.png" width="128" alt="Kyodeks 标志">

# Kyodeks

Windows 视频动态壁纸，在桌面图标后方播放。

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![最新版本](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)

[![Download Kyodeks.exe](https://img.shields.io/badge/Download-Kyodeks.exe-4A6CF7?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/oziajayakan/KyoDeks/releases/latest)

![Kyodeks 预览](ads/preview.gif)

</div>

## 功能

| 功能 | 说明 |
| --- | --- |
| 本地视频壁纸 | 在桌面图标后方播放你自己的 MP4、M4V、MOV 或 WMV 文件。 |
| 文件夹视频库 | 扫描所选文件夹及其子文件夹，最多 3 层。 |
| 缩略图与搜索 | 在后台提取预览帧，并按名称筛选视频库。 |
| 流畅循环 | 单个 Media Foundation 播放器在视频结束前跳回开头。 |
| 电池暂停 | 使用电池、开启节电模式，或前台有最大化/全屏应用时暂停。 |
| 后台引擎与托盘 | 关闭窗口只会关闭设置界面。后台引擎会继续播放壁纸并驻留托盘，菜单包括 **Buka**（打开）、**Jeda**（暂停/继续）和 **Keluar**（退出）。可选随 Windows 启动。 |
| 静音与主题 | 静音播放、深色与浅色主题、印尼语界面。 |
| 单个便携 exe | 无需安装、无需账号、不访问网络；设置保存在 `%APPDATA%\Kyodeks`。 |

## 使用方法

1. 从 [Releases](https://github.com/oziajayakan/KyoDeks/releases/latest) 下载 `Kyodeks.exe` 并运行。如出现 SmartScreen，选择 **More info → Run anyway**（应用未代码签名）。
2. 打开 **Add** 拖入视频或选择文件，或打开 **Library** 选择文件夹。
3. 在网格中点击视频即可设为壁纸。点击 **Hentikan** 停止播放。
4. 关闭窗口只会关闭设置界面；后台引擎会继续播放壁纸并保留托盘图标。托盘菜单中，**Buka** 重新打开窗口，**Jeda** 暂停或继续壁纸（暂停时变为 **Lanjutkan**），**Keluar** 完全退出。开机启动会直接运行后台引擎，不打开窗口。

<details>
<summary>技术细节与构建</summary>

### 系统要求

- Windows 10 或 11（x64）。壁纸仅显示在主显示器上。
- 播放和缩略图需要 Media Foundation 编解码器。最稳妥的选择是 MP4（H.264 + AAC）。

### 工作原理

- 界面：`eframe` / `egui` 0.29。
- 视频：Windows Media Foundation `IMFPMediaPlayer`；缩略图使用 `IMFSourceReader`。
- 托盘：`tray-icon`。文件对话框：`rfd`。
- 后台引擎：`Kyodeks.exe --engine` 负责托盘和视频播放器；界面写入 `config.txt`，并通过命名事件 `KyodeksConfigChanged` 通知引擎。
- 设置：`%APPDATA%\Kyodeks\config.txt`。
- 单实例：界面和引擎分别使用命名互斥体；再次启动 Kyodeks 会重新显示窗口。
- 图标和清单：由 `build.rs` 使用 `windres`（MinGW-w64）或 `rc.exe`（Windows SDK）编译；可用 `KYODEKS_WINDRES` 指定编译器。

### 从源码构建

需要 Rust stable 和资源编译器（`windres` 或 `rc.exe`）。

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

输出：`target\release\Kyodeks.exe`。

### 卸载

在 **Pengaturan** 中关闭 **Jalankan saat Windows mulai**，从托盘选择 **Keluar**，然后删除 `Kyodeks.exe`，并可选择删除 `%APPDATA%\Kyodeks`。

</details>

---

<sub>☕ [在 Saweria 支持开发者](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)</sub>
