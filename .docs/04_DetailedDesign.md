# 詳細設計書

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-04 |
| 文書名 | 詳細設計書 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.1 |
| 最終更新日 | 2026-12-16 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 対象範囲と要件対応

本書は、`music_dl` の現行実装モジュール（`src/main.py`, `src/ui/`, `src/core/`, `tests/`）の詳細設計を定義し、`FR-01`〜`FR-10` および `NFR-01`〜`NFR-10` との対応を明確化する。

## 2. モジュール・クラス構成

`src/` および `tests/` のモジュール一覧と責務は以下のとおりである。

| パス | 役割 | 主要シンボル |
| --- | --- | --- |
| `src/main.py` | GUI 起動エントリーポイント | `main()` |
| `src/ui/app_window.py` | メインウィンドウ・UI 通知キュー消化・入力操作 | `ModernUI`, `_drain_ui_queue()`, `_post_ui()`, `_start_download()` |
| `src/ui/theme.py` | ダークテーマ配色・フォント・余白定数 | `Theme` |
| `src/core/config.py` | 不変設定モデル・`settings.json` アトミック永続化 | `SUPPORTED_BITRATES`, `ConfigurationError`, `AppConfig`, `ConfigManager` |
| `src/core/validation.py` | URL・保存先ディレクトリの入力境界検証 | `InputValidationError`, `validate_youtube_url()`, `validate_output_directory()` |
| `src/core/download_service.py` | 環境検証・排他制御・ワーカースレッド・進捗計算・無害化 | `DownloadService`, `_create_downloader()` |
| `tests/test_config.py` | 設定読込・保存・破損フォールバック・例外の単体テスト | `ConfigManager`, `AppConfig` 検証 |
| `tests/test_validation.py` | URL・保存先検証（空白のみ拒否含む）の単体テスト | `validate_youtube_url`, `validate_output_directory` 検証 |
| `tests/test_download_service.py` | オプション構築・進捗計算・二重実行防止・URL マスクの単体テスト | `FakeDownloader` を用いたモック検証 |

## 3. 処理ロジック・状態遷移

### 入力検証（`src/core/validation.py`）

1. **`validate_youtube_url(value: str) -> str`**:
   - 前後空白を除去し、空文字なら `InputValidationError`。
   - スキームが `http` / `https`、かつホスト名が `youtube.com` / `*.youtube.com` または `youtu.be` / `*.youtu.be` であることを検証する。
   - クエリに `list` キーが存在する場合はプレイリストとして拒否する。
   - `youtube.com` 系は `/watch?v=ID`（`v` は1つ）、`/shorts/ID`、`/live/ID`、`/embed/ID`、`/v/ID`、`youtu.be` 系は `/ID` を受け付ける。ID は半角英数字、ハイフン、下線の11文字。動画 ID をパスに含む youtube.com 形式では `videoseries` と `live_stream` を拒否する。空の `list`、認証情報やポートの指定も拒否する。
2. **`validate_output_directory(value: str) -> Path`**:
   - `not value.strip()` を `Path` 解釈前に拒否する（2026-10-16 承認パッチ）。
   - `Path(value).expanduser()` 展開後、`exists()`, `is_dir()`, `os.access(directory, os.W_OK)` をすべて満たす場合のみ `directory.resolve()` を返す。

### 進捗率（Progress）の計算式（`DownloadService._calculate_progress`）

画面上の進捗率 $P \in [0.0, 1.0]$ は、音声取得段階と FFmpeg 変換段階を区別して以下のように算出する。

1. **音声ダウンロード中（`status == "downloading"`）**:
   取得済みバイト数を $D$（`downloaded_bytes`）、総バイト数または推定総バイト数を $T$（`total_bytes` または `total_bytes_estimate`）とし、$T > 0$ のとき次式で計算する。
   $$P = \max\left(0.0, \min\left(\frac{D}{T}, 0.94\right)\right)$$
   バイト数が取得できない場合は `_percent_str` から数値を正規表現抽出し 100 で割って $[0.0, 0.94]$ にクリップする（抽出不可時は `0.0`）。
2. **音声取得完了・MP3 変換開始（`status == "finished"`）**: $P = 0.95$（「MP3 に変換しています」）。
3. **全処理完了時** は `yt-dlp` の `requested_downloads` が1件で、`filepath` が指定先直下の空でない MP3 ファイルを指すときだけ $P = 1.00$ とする。確認できなければ失敗を通知する。再生可否は別途確認する。

### 画面・操作との連携

`DownloadService` は UI に依存せず、3 種のコールバック型を受け取る。

- `ProgressCallback = Callable[[float, str], None]`
- `LogCallback = Callable[[str, str], None]`
- `FinishCallback = Callable[[bool, str], None]`

`ModernUI` はこれらを `_post_ui()` でラップして `queue.Queue` に投入し、メインスレッドの `after(50, _drain_ui_queue)` で 50ms ごとに取り出して進捗バー・ステータスバッジ・詳細ログを更新する。画面状態遷移の正本は [05_UIOperationDesign.md](05_UIOperationDesign.md) を参照。

## 4. データモデル・入出力

### `AppConfig` と `settings.json` スキーマ

`settings.json` は作業ディレクトリに UTF-8（改行 LF）で保存される JSON オブジェクトである。

```json
{
  "save_dir": "C:\\Users\\username\\Downloads",
  "bitrate": "192"
}
```

| フィールド名 | 型 | 必須/任意 | 許可値・制約 | デフォルト値 |
| --- | --- | --- | --- | --- |
| `save_dir` | `str` | 任意 | 空白文字のみは不可（`ValueError`）。`Path(save_dir).expanduser()` で展開される。 | `<ユーザーホーム>\Downloads` |
| `bitrate` | `str` | 任意 | `SUPPORTED_BITRATES = ("128", "192", "320")` のいずれか（数値型不可）。 | `"192"` |

- 未知のキーは無視される。ルートが JSON オブジェクトでない場合、型不正または許可外ビットレートが含まれる場合は `ConfigManager.load()` が `last_warning` に理由を記録し、`AppConfig.default()` へフォールバックする。

### 実行状態と排他管理

- `DownloadService` は `_state_lock = threading.Lock()` と `_is_running: bool` を保持し、`run_download()` 開始時に排他獲得する。すでに実行中なら `False` を返して二重起動を防ぐ。
- `_download_worker()` の `finally` 節で必ず `_is_running = False` へ戻し、`finish_callback(success, finish_message)` を呼び出す。

## 5. インターフェース・契約

| 名称 | シグネチャ / 契約 | 実装箇所 |
| --- | --- | --- |
| `ConfigManager.load()` | `() -> AppConfig`。ファイル不在・破損時は既定値を返し、`last_warning` に理由を設定。 | `src/core/config.py` |
| `ConfigManager.save(config)` | `settings.json.tmp` へ書込・`flush`・`os.fsync`・`replace`。失敗時は一時ファイル削除後に `ConfigurationError`。 | `src/core/config.py` |
| `DownloadService.validate_environment()` | `self._executable_finder("ffmpeg") is not None` を返す。 | `src/core/download_service.py` |
| `DownloadService.run_download(...)` | 検証失敗時は `InputValidationError` / `RuntimeError` 送出。既に実行中なら `False`、ワーカー起動成功時 `True`。 | `src/core/download_service.py` |
| `DownloadService.wait(timeout)` | アクティブワーカーの終了待機（終了確認・テスト用）。 | `src/core/download_service.py` |
| `DownloadService._build_options(...)` | `yt_dlp.YoutubeDL` 向けオプション辞書を構築（詳細は [07_ExternalIntegration.md](07_ExternalIntegration.md)）。 | `src/core/download_service.py` |

## 6. 例外処理・リトライ・ログ

| 例外・事象 | 検知・送出箇所 | アプリケーションの挙動 |
| --- | --- | --- |
| URL または保存先の不正 | `InputValidationError` | ワーカーを起動せず、ステータス `ERROR` で理由を表示。 |
| 設定保存の I/O 失敗 | `ConfigurationError` | 残存 `.tmp` ファイルを `unlink(missing_ok=True)` で削除し、既存設定を維持してエラー通知。 |
| FFmpeg 未検出 | `validate_environment()` / `RuntimeError` | 起動時は開始ボタン無効化。開始時検査で検出時は通信せず拒否。 |
| ワーカー起動失敗 | `worker.start()` の `RuntimeError` | Lock 下で `_is_running = False` と `_worker_thread = None` へ復帰して再送出。 |
| `yt-dlp` / FFmpeg 実行時例外 | `_download_worker()` 内 `except Exception` | `_safe_error_message()` で `https?://\S+` を `[URL]` へ置換、空白正規化・最大 300 文字（空時は例外クラス名）にしてログ出力。 |
| 動画タイトルのログ出力 | `_safe_title()` | 非表示制御文字を除去（`character.isprintable()`）し、最大 100 文字に切り詰めて出力。 |

## 7. テスト観点・検証

- **DI による外部非依存テスト**: `DownloadService.__init__` は `ydl_factory` と `executable_finder` をキーワード引数で差し替え可能としており、外部 YouTube・実 FFmpeg なしで単体テストできる。
- **検証コマンド**:
  - `.\.venv\Scripts\python.exe -m pytest`
  - `.\.venv\Scripts\python.exe -m ruff check src tests`
  - `.\.venv\Scripts\python.exe -m black --check src tests`
  - `.\.venv\Scripts\python.exe -m pyright`
- **テスト境界**: `tests/` 配下に 3 テストモジュール。実 YouTube・実 FFmpeg・GUI 操作は [05_UIOperationDesign.md](05_UIOperationDesign.md) §8 の手動受入対象。

## 8. 制約・関連文書

- 基本設計書: [03_BasicDesign.md](03_BasicDesign.md)
- UI操作設計書: [05_UIOperationDesign.md](05_UIOperationDesign.md)
- 用語・定義集: [06_Glossary.md](06_Glossary.md)
- 外部サービス・API連携設計書: [07_ExternalIntegration.md](07_ExternalIntegration.md)
