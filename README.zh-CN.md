<div align="center">

# 🌌 Kyodeks

**Windows 视频动态壁纸**

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)

**[📥 下载 Kyodeks.exe](https://github.com/oziajayakan/KyoDeks/releases/latest)**

![Kyodeks](ads/preview.gif)

</div>

## 功能

- 将本地 MP4、M4V、MOV 或 WMV 视频设为桌面图标后方的壁纸
- Library 可读取整个文件夹及子文件夹（3 层）
- 使用电池、开启节电模式或有窗口最大化/全屏时自动暂停
- 静音、Windows 起動時の実行、系统托盘（**Buka** / **Jeda** / **Keluar**）、深色与浅色主题
- 单个便携 .exe，离线使用，无需账号，应用内无广告

## 使用方法

1. 从 Releases 下载并运行 `Kyodeks.exe`。如出现 SmartScreen，选择 **More info → Run anyway**（程序未做代码签名）。
2. 在 **Add** 中拖入视频，或在 **Library** 中选择文件夹。
3. 点击视频即可设为壁纸。
4. 关闭窗口只会关闭设置窗口。后台引擎（`Kyodeks.exe --engine`）会继续播放壁纸并保留托盘图标。托盘菜单中，**Buka** 打开窗口，**Jeda** 暂停或继续播放壁纸（暂停时变为 **Lanjutkan**），**Keluar** 完全退出。左键单击托盘图标也会打开窗口。开机启动会直接运行后台引擎，不打开窗口。

> 软件界面为印尼语：Add = 添加，Library = 视频库，Pengaturan = 设置，Buka = 打开，Jeda = 暂停，Lanjutkan = 继续，Keluar = 退出。

## 系统要求

Windows 10 或 11。壁纸仅显示在主显示器上。推荐使用 MP4（H.264 + AAC）。

## 卸载

关闭开机启动，从托盘退出，然后删除 `Kyodeks.exe`（可选删除 `%APPDATA%\Kyodeks`）。

## 从源码构建

需要 Rust stable 以及 `windres`（MinGW-w64）或 `rc.exe`（Windows SDK）。

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

---

☕ [支持开发者](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)
