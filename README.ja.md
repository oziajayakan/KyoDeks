<div align="center">

# 🌌 Kyodeks

**Windows 向け動画ライブ壁紙**

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Release](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)

**[📥 Kyodeks.exe をダウンロード](https://github.com/oziajayakan/KyoDeks/releases/latest)**

![Kyodeks](ads/preview.gif)

</div>

## 機能

- 手持ちの MP4・M4V・MOV・WMV をデスクトップアイコンの背後で再生
- Library はフォルダーとサブフォルダー（3 階層）を読み込み
- バッテリー駆動、バッテリー節約機能、最大化や全画面のアプリがあるときは一時停止
- ミュート、Windows 起動時の実行、システムトレイ（**Buka** / **Jeda** / **Keluar**）、ダーク／ライトテーマ
- 単体の .exe、オフライン動作、アカウント不要、アプリ内広告なし

## 使い方

1. Releases から `Kyodeks.exe` をダウンロードして実行します。SmartScreen が出たら **More info → Run anyway** を選びます（コード署名はありません）。
2. **Add** に動画をドロップするか、**Library** でフォルダーを選びます。
3. 動画をクリックすると壁紙になります。
4. ウィンドウを閉じるのは設定ウィンドウだけです。バックグラウンドエンジン（`Kyodeks.exe --engine`）が壁紙の再生とトレイアイコンを維持します。トレイメニューの **Buka** でウィンドウを開き、**Jeda** で壁紙を一時停止／再開（一時停止中は **Lanjutkan** に変わります）、**Keluar** で完全に終了します。トレイアイコンの左クリックでもウィンドウが開きます。Windows 起動時の実行ではバックグラウンドエンジンだけが起動し、ウィンドウは開きません。

> アプリの表示はインドネシア語です：Add = 追加、Library = ライブラリ、Pengaturan = 設定、Buka = 開く、Jeda = 一時停止、Lanjutkan = 再開、Keluar = 終了。

## 動作環境

Windows 10 または 11。壁紙はメインモニターのみに表示されます。MP4（H.264 + AAC）を推奨します。

## アンインストール

自動起動をオフにしてトレイから終了し、`Kyodeks.exe` を削除します（必要に応じて `%APPDATA%\Kyodeks` も）。

## ソースからビルド

Rust stable と `windres`（MinGW-w64）または `rc.exe`（Windows SDK）が必要です。

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

---

☕ [開発者を支援](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)
