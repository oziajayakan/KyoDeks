<div align="center">

<img src="ads/logo.png" width="128" alt="Kyodeks ロゴ">

# Kyodeks

Windows 向けの動画ライブ壁紙。デスクトップアイコンの背後で再生します。

[English](README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![最新リリース](https://img.shields.io/github/v/release/oziajayakan/KyoDeks?style=for-the-badge)](https://github.com/oziajayakan/KyoDeks/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)

[![Download Kyodeks.exe](https://img.shields.io/badge/Download-Kyodeks.exe-4A6CF7?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/oziajayakan/KyoDeks/releases/latest)

![Kyodeks プレビュー](ads/preview.gif)

</div>

## 機能

| 機能 | 内容 |
| --- | --- |
| ローカル動画壁紙 | 手持ちの MP4・M4V・MOV・WMV ファイルをデスクトップアイコンの背後で再生します。 |
| フォルダーライブラリ | 選択したフォルダーとサブフォルダーを最大 3 階層までスキャンします。 |
| サムネイルと検索 | バックグラウンドでプレビュー画像を生成し、名前でライブラリを絞り込みます。 |
| スムーズなループ | 1 つの Media Foundation プレーヤーが動画の終了直前に先頭へ戻ります。 |
| バッテリー時の一時停止 | バッテリー駆動、バッテリー節約機能、最大化・全画面アプリが前面にあるときに一時停止します。 |
| バックグラウンドエンジンとトレイ | ウィンドウを閉じるのは設定画面だけです。バックグラウンドエンジンが壁紙の再生とトレイ常駐を続け、**Buka**（開く）、**Jeda**（一時停止／再開）、**Keluar**（終了）を選べます。Windows 起動時の実行は任意です。 |
| ミュートとテーマ | 無音再生、ダーク／ライトテーマ、インドネシア語の画面。 |
| 単体のポータブル exe | インストーラー不要、アカウント不要、ネットワークアクセスなし。設定は `%APPDATA%\Kyodeks` に保存されます。 |

## 使い方

1. [Releases](https://github.com/oziajayakan/KyoDeks/releases/latest) から `Kyodeks.exe` をダウンロードして実行します。SmartScreen が出たら **More info → Run anyway** を選びます（コード署名はありません）。
2. **Add** を開いて動画をドラッグするかファイルを選ぶ、または **Library** を開いてフォルダーを選択します。
3. グリッドの動画をクリックすると壁紙に設定されます。停止するには **Hentikan** を押します。
4. ウィンドウを閉じるのは設定画面だけです。バックグラウンドエンジンが壁紙の再生とトレイアイコンを維持します。トレイメニューの **Buka** でウィンドウを開き、**Jeda** で壁紙を一時停止／再開（一時停止中は **Lanjutkan** に変わります）、**Keluar** で完全に終了します。Windows 起動時の実行ではバックグラウンドエンジンだけが起動し、ウィンドウは開きません。

<details>
<summary>技術的な詳細とビルド</summary>

### 動作環境

- Windows 10 または 11（x64）。壁紙はメインモニターにのみ表示されます。
- 再生とサムネイルには Media Foundation のコーデックが必要です。MP4（H.264 + AAC）が最も安全です。

### 仕組み

- UI：`eframe` / `egui` 0.29。
- 動画：Windows Media Foundation `IMFPMediaPlayer`。サムネイルは `IMFSourceReader` を使用します。
- トレイ：`tray-icon`。ファイルダイアログ：`rfd`。
- バックグラウンドエンジン：`Kyodeks.exe --engine` がトレイと動画プレーヤーを担当します。UI は `config.txt` を書き込み、名前付きイベント `KyodeksConfigChanged` でエンジンに通知します。
- 設定：`%APPDATA%\Kyodeks\config.txt`。
- 単一インスタンス：UI とエンジンそれぞれに名前付きミューテックスを使用。Kyodeks をもう一度起動するとウィンドウが再表示されます。
- アイコンとマニフェスト：`build.rs` が `windres`（MinGW-w64）または `rc.exe`（Windows SDK）でコンパイルします。`KYODEKS_WINDRES` でコンパイラーを指定できます。

### ソースからビルド

Rust stable とリソースコンパイラー（`windres` または `rc.exe`）が必要です。

```bash
git clone https://github.com/oziajayakan/KyoDeks.git
cd KyoDeks
cargo build --release
```

出力：`target\release\Kyodeks.exe`。

### アンインストール

**Pengaturan** で **Jalankan saat Windows mulai** をオフにし、トレイから **Keluar** を選んでから、`Kyodeks.exe` と必要なら `%APPDATA%\Kyodeks` を削除します。

</details>

---

<sub>☕ [Saweria で開発者を支援](https://saweria.co/kyokundesu) · [@oziajayakan](https://github.com/oziajayakan)</sub>
