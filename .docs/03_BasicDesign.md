# 基本設計書

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-03 |
| 文書名 | 基本設計書 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.1 |
| 最終更新日 | 2026-12-16 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 設計対象と前提

Music DL（`music_dl`）は、ローカル PC 上で安全かつ軽快に動作するデスクトップアプリケーションとして、以下の4つの設計原則を採用する。

1. **プレゼンテーション層とコア層の厳格分離**: GUI（`src/ui`）に `yt-dlp` や FFmpeg 固有の呼び出しを持たせず、検証・設定・取得変換をすべてコア層（`src/core`）へ委譲する。依存方向は常に `起動境界 → src/ui → src/core` の単一方向とする。
2. **スレッド安全性（UI Queue パターン）**: CustomTkinter のウィジェットはスレッドセーフではないため、バックグラウンドのワーカースレッドは UI 部品を直接触らず、`queue.Queue` へイベントを積み、GUI メインスレッド側が 50ms 周期でポーリングして描画を更新する。
3. **単一実行状態の排他管理**: 実行中フラグ（`_is_running`）の所有権を `DownloadService` に一元化し、`threading.Lock` によって二重起動を防止する。
4. **不変設定とアトミック保存**: 設定値 `AppConfig` は不変データクラス（`frozen=True, slots=True`）とし、保存時は一時ファイル書込・`flush`・`os.fsync`・`Path.replace` により破損を防止する。

## 2. 全体アーキテクチャ

```mermaid
flowchart TB
    subgraph Entry["起動境界"]
        PS["run.ps1 (PowerShell)"]
        Main["src/main.py (main)"]
    end

    subgraph UI["プレゼンテーション層 (src/ui)"]
        Win["app_window.py (ModernUI)"]
        Theme["theme.py (Theme)"]
    end

    subgraph Core["コア層 (src/core)"]
        Val["validation.py (URL / 保存先検証)"]
        Cfg["config.py (AppConfig / ConfigManager)"]
        Svc["download_service.py (DownloadService)"]
    end

    subgraph Ext["外部・ローカル境界"]
        Set[("settings.json")]
        YtDlp["yt-dlp SDK -> YouTube"]
        FF["FFmpeg (PATH)"]
        Out[("出力先フォルダ (*.mp3)")]
    end

    PS --> Main --> Win
    Win --> Theme
    Win --> Val
    Win --> Cfg
    Win --> Svc
    Cfg <--> Set
    Svc --> Val
    Svc --> YtDlp
    Svc --> FF
    YtDlp --> FF --> Out
```

## 3. 主要コンポーネントと責務

| 層 / ファイル | 主要クラス・関数 | 責務 | 依存先 |
| --- | --- | --- | --- |
| 起動境界 `run.ps1` | PowerShell スクリプト | `py`（Python 3.14）と `ffmpeg` の PATH 確認、必要時の `.venv` 作成・依存導入、`python -m src.main` の起動 | OS 環境、`requirements.txt` |
| 起動境界 `src/main.py` | `main()` | `ModernUI` インスタンスの生成とメインイベントループ開始 | `src/ui/app_window.py` |
| プレゼンテーション層 `src/ui/app_window.py` | `ModernUI` | ウィンドウ構築、入力受付、UI 通知キュー（50ms 周期）の消化、状態表示・進捗バー・詳細ログ更新 | `src/ui/theme.py`, `src/core/*` |
| プレゼンテーション層 `src/ui/theme.py` | `Theme` | ダークテーマのカラーパレット、フォント、余白・角丸定数の一元管理 | なし |
| コア層 `src/core/download_service.py` | `DownloadService` | FFmpeg 存在確認、`yt-dlp` オプション構築、単一ワーカースレッド制御、進捗計算、エラー URL マスク | `yt_dlp`, `shutil`, `threading`, `config.py`, `validation.py` |
| コア層 `src/core/config.py` | `AppConfig`, `ConfigManager` | 設定値の型・許可値検証、`settings.json` の読込・アトミック置換保存、破損時の既定値フォールバック | 標準ライブラリ（`json`, `os`, `pathlib`） |
| コア層 `src/core/validation.py` | `validate_youtube_url()`, `validate_output_directory()` | YouTube 単一動画 URL 検証（`list` 拒否）、保存先ディレクトリの存在・書込権限（`os.W_OK`）検証 | 標準ライブラリ（`urllib.parse`, `re`, `os`, `pathlib`） |

## 4. 機能構成と機能間連携

### 取得・変換と非同期スレッド制御

```mermaid
sequenceDiagram
    actor User as 利用者
    participant UI as ModernUI (GUI Thread)
    participant Queue as UI Queue (queue.Queue)
    participant Svc as DownloadService
    participant Worker as Worker Thread (music-dl-worker)
    participant YtDlp as yt-dlp / FFmpeg

    User->>UI: 「MP3をダウンロード」押下 (または Enter)
    UI->>Svc: run_download(url, config, callbacks...)
    Svc->>Svc: URL・保存先・FFmpeg 検証 & Lock 下で _is_running 確認
    Svc->>Worker: デーモンスレッド起動 (_is_running = True)
    UI->>UI: 入力欄・ボタンを無効化 (状態: WORKING)
    loop 音声取得中
        Worker->>YtDlp: extract_info(url, download=True)
        YtDlp-->>Worker: progress_hook (status="downloading")
        Worker->>Queue: 進捗通知 (0.00 〜 0.94)
    end
    YtDlp-->>Worker: progress_hook (status="finished")
    Worker->>Queue: 進捗通知 (0.95, "MP3 に変換しています")
    YtDlp->>YtDlp: FFmpegExtractAudio (MP3 変換)
    YtDlp-->>Worker: 変換完了 (info_dict)
    Worker->>Worker: 指定先の MP3 ファイルとサイズを確認
    Worker->>Queue: 成功ログ
    Worker->>Svc: finally: _is_running = False
    Worker->>Queue: 完了通知 (success=True)
    Queue-->>UI: _drain_ui_queue() (50ms 周期)
    UI->>UI: 進捗 1.0・状態 DONE・URL クリア・操作再有効化
```

### 起動・設定ロードと設定変更

1. 起動時に `ConfigManager.load()` が作業ディレクトリの `settings.json` を読み込む。未作成・JSON 不正・型不正・許可外ビットレート時は既定値（`<ユーザーホーム>\Downloads`, `"192"`）へフォールバックし、警告を `last_warning` 経由でログ記録する。
2. `DownloadService.validate_environment()` が `shutil.which("ffmpeg")` を確認し、未検出時は開始ボタンを無効化して `ERROR` を表示する。
3. 保存先または音質の変更時は `AppConfig.with_save_dir()` / `with_bitrate()` で検証済み不変インスタンスを生成し、`ConfigManager.save()` で `settings.json.tmp` → `flush` / `os.fsync` → `Path.replace` を行う。

## 5. データ構成と外部境界

- **外部ネットワーク**: YouTube（`yt-dlp` 経由の HTTPS のみ）。認証情報・Cookie・独自テレメトリは送信しない。
- **外部バイナリ**: `PATH` 上の `ffmpeg.exe`。未検出時はネットワーク通信前に拒否する。
- **ローカル永続データ**: プロジェクトルートの `settings.json`（`save_dir`, `bitrate` のみ）と、利用者指定フォルダへの `*.mp3` 出力。データベース・ダウンロード履歴・永続ログファイルは持たない。

詳細は [07_ExternalIntegration.md](07_ExternalIntegration.md) および [04_DetailedDesign.md](04_DetailedDesign.md) を参照。

## 6. 正常・異常時の基本動作

- **正常時**: 事前検証通過後、単一ワーカースレッドが `yt-dlp` で取得（`0.00`〜`0.94`）→ FFmpeg で MP3 変換（`0.95`）→ 完了（`1.00`, `DONE`）を `queue.Queue` 経由で通知する。
- **異常時**: 不正入力・FFmpeg 不在はワーカー起動前に遮断（`ERROR`）。実行時例外は `_safe_error_message()` で URL を `[URL]` にマスクし、`finally` で排他ロックを解放して詳細ログを自動展開する。

### 技術選定と構成判断

| 領域 | 採用技術 | 採用理由・制約 |
| --- | --- | --- |
| 言語・実行基盤 | Python 3.14（Windows） | 基準実行環境。`py -3.14` と `.venv` により環境再現性を確保。 |
| GUI フレームワーク | `customtkinter==5.2.2` | 標準 Tkinter ベースでダークテーマのモダン UI を軽量に構築可能。 |
| 音声取得・変換 | `yt-dlp==2026.3.17` + FFmpeg | YouTube 音声ストリーム取得と `FFmpegExtractAudio` 後処理を統一オプションで制御。 |
| 品質検査 | `pytest`, `ruff`, `black`, `pyright` | `pyproject.toml` に設定を集約（行長 100、Pyright `basic`）。テストは外部依存を DI（`ydl_factory`, `executable_finder`）でモック化。 |

## 7. セキュリティ・運用設計

- **境界検証**: `validate_youtube_url()` と `validate_output_directory()` を `DownloadService.run_download()` で一度だけ実行し、不正入力をワーカー起動前に遮断する。
- **プライバシー保護**: 例外メッセージ内の URL を `_safe_error_message()` で `[URL]` へ置換し、動画タイトルは `_safe_title()` で制御文字除去・最大 100 文字へ制限する。
- **デーモンスレッドの制約**: ワーカースレッドは `daemon=True` で起動するため、処理中に終了確認ダイアログ（`UI-004`）で強制終了した場合は未完成一時ファイルの自動削除を保証しない。

## 8. 設計判断と参照

- システム概要: [01_Overview.md](01_Overview.md)
- 要件定義書: [02_Requirements.md](02_Requirements.md)
- 詳細設計書: [04_DetailedDesign.md](04_DetailedDesign.md)
- UI操作設計書: [05_UIOperationDesign.md](05_UIOperationDesign.md)
- 外部サービス・API連携設計書: [07_ExternalIntegration.md](07_ExternalIntegration.md)
- インタラクティブシステム図解: [08_SystemFlow.html](08_SystemFlow.html)
