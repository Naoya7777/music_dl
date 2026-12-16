# UI操作設計書

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-05 |
| 文書名 | UI操作設計書 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.1 |
| 最終更新日 | 2026-12-16 |
| 文書状態 | DRAFT |
| 根拠コミット | 63fa8b5558769b3db1915332adf74312101ea14e |
| 管理責任者 | music_dl Maintainer |

## 1. 対象利用者と画面方針

動画の URL を貼り付けて「MP3をダウンロード」を押す。保存先や音質を毎回選び直す必要はない。

## 2. 情報設計・ナビゲーション

初期画面は 500 × 300。左下は保存先を開くボタン、右上の「設定」は保存先と音質を変更するボタン。設定とエラー詳細は必要なときだけ下へ展開する。

## 3. 画面一覧・遷移

| ID | 表示 | 操作 | 要件 |
| --- | --- | --- | --- |
| UI-001 | メイン画面 | 手入力または貼り付け、保存開始、設定、保存先を開く | FR-01〜07、FR-10 |
| UI-002 | フォルダ選択 | 設定の「保存先を変更」から開く。取り消すと元のまま | FR-04、FR-05 |
| UI-003 | エラー詳細 | 取得・変換・保存失敗時に原因を表示。URL は隠す | FR-06、NFR-07、NFR-08 |
| UI-004 | 終了確認 | 処理中に閉じると表示。「はい」は保存成功後に終了。「いいえ」は画面を残す。失敗時はどちらも画面を残す | FR-06、FR-07 |

## 4. 画面要素・表示内容

状態名は設計上の識別子で、画面では日本語で案内する。

| 状態 | 画面の動作 |
| --- | --- |
| `READY` | 動画 URL の入力を案内する。 |
| `WORKING` | 入力・開始・設定変更を無効化。取得中は進捗と残り時間、変換中は進捗95%と変換中の表示。 |
| `DONE` | 進捗バーを隠し、入力欄を空にする。左下のボタンから保存先を開ける。 |
| `CHECK` | 貼り付ける文字列がない場合などに対処を案内する。 |
| `ERROR` | 原因を表示し、入力は残す。起動時に FFmpeg がなければ開始できない。 |

## 5. 操作・入力・フィードバック

保存先の初期値はユーザーの Downloads。音質は 128 / 192 / 320 kbps から選び、初期値は 192 kbps。変更は直ちに保存し、保存に失敗した場合は元の設定に戻す。同名曲は「曲名 (2).mp3」のように別名で保存する。

## 6. 状態・エラー・権限制御

<a id="d-98bbb2166f"></a>

### 導入・起動手順（使い方ガイド）

- **前提環境**: Windows、Python 3.14 + Python Launcher（`py -3.14 --version`）、`PATH` 上の FFmpeg（`ffmpeg -version`）。
- **標準起動（`run.ps1`）**: プロジェクトルートで以下を実行する（`py` / `ffmpeg` 確認 → 未作成時のみ `.venv` 作成・`requirements.txt` 導入 → `python -m src.main` 起動）。

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

- **手動構築・直接起動**（相対インポート解決のため必ず `-m src.main` で起動する）:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.main
```

### トラブルシューティング

| 症状 | 主な原因 | 確認・対処手順 |
| --- | --- | --- |
| `run.ps1` 実行時に起動せず終了する | Python 3.14 または FFmpeg 未導入・PATH 未設定、初回依存導入の通信エラー | `py -3.14 --version` と `ffmpeg -version` を確認。破損時は `.venv` を削除して再実行する。 |
| 起動直後から開始ボタンが押せない | 起動時の環境検査で `ffmpeg` 未検出 | `ffmpeg.exe` の配置先を `PATH` へ追加してアプリを再起動する。 |
| URL 入力後に開始前エラーになる | 空欄、YouTube 以外のドメイン、動画を特定できない形式、または `list` 付き URL | `https://www.youtube.com/watch?v=...` または `https://youtu.be/...` の単一動画 URL を指定する。 |
| 取得・変換途中で `ERROR` になる | 動画の非公開・地域制限、ネットワーク切断、保存先権限・容量不足、YouTube 仕様変更 | 自動展開された詳細ログ（`UI-003`）を確認し、空き容量・再生可否・`yt-dlp` 互換性を確認する。 |
| `settings.json` の設定が初期化された | JSON の手動編集ミスや不正値検出 | 安全のため既定値（`Downloads` / `192k`）へリセットされるため、画面上から再設定する。 |

## 7. アクセシビリティ・レスポンシブ

- ダークテーマ配色（`Theme` クラス一元管理）と色と日本語の案内併用による視認性確保。
- キーボードショートカット（`Enter` 開始、`Ctrl+L` URL 欄フォーカス）を提供。厳密な WCAG 基準は未設定。

## 8. 受入条件・参照

### 自動検査コマンド（開発・保守時）

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m black --check src tests
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m pyright
```

### 手動受入試験チェックリスト（9項目）

Windows で画面を開く試験は `.\.venv\Scripts\python.exe -m pytest tests/gui_smoke.py` で個別に実行する。取得と変換は模擬処理のため、リリース判断時は権利確認済みの短い動画で以下を確認する。

1. `run.ps1` からエラーなく GUI が起動し、`READY` になること。
2. 保存先フォルダと 3 種類のビットレート（`128k` / `192k` / `320k`）を変更でき、再起動後も `settings.json` から復元されること。
3. 有効な単一動画 URL から MP3 が生成され、音声プレイヤーで正常再生できること（`FR-02`）。
4. 取得・変換中もウィンドウ移動が応答し、2 件目の開始ボタンが無効化されること（`FR-07`, `NFR-02`）。
5. 完了後に URL 欄がクリアされ、左下から保存先を開けること。再度保存しても元のファイルが残ること。
6. 空 URL、YouTube 以外の URL、プレイリスト URL、無効な保存先を指定した際、開始前に `ERROR` と理由が表示されること（`FR-08`）。
7. 処理中にウィンドウ閉じるボタン押下で `UI-004` が表示され、「いいえ」で継続、「はい」で成功時だけ終了すること。
8. FFmpeg を PATH から外して起動した際、理由が表示され開始ボタンが無効化されること（`FR-10`）。
9. 通信エラー発生時、詳細ログ内の URL が `[URL]` にマスクされること（`NFR-07`）。

### 関連文書

- システム概要: [01_Overview.md](01_Overview.md)
- 要件定義書: [02_Requirements.md](02_Requirements.md)
- 詳細設計書: [04_DetailedDesign.md](04_DetailedDesign.md)
- 外部サービス・API連携設計書: [07_ExternalIntegration.md](07_ExternalIntegration.md)
- クイックスタート: [README](../README.md)
