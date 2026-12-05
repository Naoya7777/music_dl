# 外部サービス・API連携設計書

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-07 |
| 文書名 | 外部サービス・API連携設計書 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.0 |
| 最終更新日 | 2026-12-05 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 連携対象と目的

Music DL（`music_dl`）は独自のバックエンドサーバーや外部データベースを持たず、ローカル PC 上から YouTube（HTTPS）、`yt-dlp` SDK、FFmpeg 実行バイナリ、およびローカルファイルシステムのみと連携する。

- 認証情報（API キー、OAuth トークン、ブラウザ Cookie 等）の保持・送信、および独自テレメトリ送信は一切行わない。
- 外部通信を行う前に URL・保存先・FFmpeg の存在を必ず事前検証し、不正入力や環境不備をローカル境界で遮断する。

## 2. 連携全体構成

`ModernUI` → `DownloadService`（`src/core/download_service.py`）を唯一の外部境界とし、`yt-dlp` SDK 経由で YouTube（HTTPS）へ接続、後処理で `PATH` 上の FFmpeg を起動してローカル保存先へ MP3 を出力する。

## 3. サービス・API一覧

| 連携ID | 連携先 | 種別 | 役割・通信方式 | 認証・秘密情報 | 実装モジュール |
| --- | --- | --- | --- | --- | --- |
| EXT-001 | YouTube | 外部 Web サービス | 単一動画 URL からのメディア情報・音声ストリーム取得（HTTPS） | なし（Cookie / API キー不使用） | `src/core/download_service.py` |
| EXT-002 | `yt-dlp` | Python SDK (`YoutubeDL`) | ストリーム解析・ダウンロード制御・FFmpeg 後処理呼び出し（`2026.3.17` 固定） | なし | `src/core/download_service.py` (`_create_downloader`, `_build_options`) |
| EXT-003 | FFmpeg | 外部実行バイナリ (`ffmpeg.exe`) | 音声ストリームの MP3 エンコード（`PATH` 経由で実行） | なし | `DownloadService.validate_environment()` |
| EXT-004 | ローカルファイルシステム | OS ストレージ | `settings.json` のアトミック保存および出力先フォルダへの MP3 保存 | 利用者指定パス | `src/core/config.py`, `src/core/validation.py` |

## 4. 認証・認可・機密情報

- API キー、ログイン認証情報、ブラウザ Cookie、個人情報を設定ファイル・コード・ログへ一切含めない。
- エラーログ出力時は `DownloadService._safe_error_message()` で `https?://\S+` を `[URL]` へマスクし、最大 300 文字に整形する（`NFR-07`）。
- 動画タイトルは `DownloadService._safe_title()` で非表示制御文字を除去し、最大 100 文字に制限する。

## 5. データ契約・変換

`DownloadService._build_options()` が構築して `yt_dlp.YoutubeDL(options)` へ渡すオプション契約は以下のとおりである。

| オプションキー | 設定値 | 設計上の意図・役割 |
| --- | --- | --- |
| `format` | `"bestaudio/best"` | 利用可能な最高品質の音声ストリーム（またはフォールバックとして最良フォーマット）を選択する。 |
| `outtmpl` | `str(output_directory / "%(title)s.%(ext)s")` | 指定保存先フォルダ配下に動画タイトルベースで出力する。 |
| `noplaylist` | `True` | URL 検証に加え、SDK 側でもプレイリスト展開を明示的に無効化する。 |
| `postprocessors` | `[{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": config.bitrate}]` | 取得完了後に FFmpeg で指定ビットレート（`"128"`, `"192"`, `"320"`）の MP3 へ変換する。 |
| `progress_hooks` | `[progress_hook]` | `downloading` 時のバイト進捗（`0.00`〜`0.94`）および `finished` 時の変換開始（`0.95`）を捕捉する。 |
| `quiet` / `no_warnings` | `True` / `True` | 標準出力への直接出力を抑制し、GUI 通知キューへメッセージを一元化する。 |
| `socket_timeout` | `30` | 個別ソケット通信の無応答タイムアウトを 30 秒に制限する（`NFR-05`）。 |
| `retries` | `3` | HTTP 通信エラー時の通常再試行回数を最大 3 回とする（`NFR-05`）。 |
| `fragment_retries` | `3` | 分割ストリーム取得失敗時の再試行回数を最大 3 回とする（`NFR-05`）。 |

## 6. 通信・障害・再試行

1. **タイムアウト・再試行の範囲**: `socket_timeout=30`, `retries=3`, `fragment_retries=3` は個々のソケット通信およびフラグメント取得に適用され、動画全体の総処理時間を 30 秒に制限するものではない。
2. **上限超過時の挙動**: HTTP 429 等のレート制限に対する独自バックオフやレジューム機能は持たず、リトライ上限超過時は例外捕捉後に詳細ログへマスク済みエラーを記録し、ステータスを `ERROR` へ遷移させる。
3. **FFmpeg 事前検査**: 起動時および `run_download()` 開始時に `shutil.which("ffmpeg")` を確認し、不在時はネットワーク通信を行わずに拒否する（`FR-10`）。
4. **ファイル名衝突・一時ファイル**: Windows 禁止文字置換、同名ファイル処理、変換失敗時の `.part` 一時ファイル等の扱いは `yt-dlp` の標準動作へ委譲する。

## 7. 制限・監視・運用

- 認証情報・Cookie・テレメトリ送信は一切行わず、エラーログ内の URL を `[URL]` へマスクする。
- YouTube 仕様変更による抽出失敗時は、明示依頼に基づき `requirements.txt` の `yt-dlp` バージョン更新とテスト・手動確認を実施する。

## 8. テスト・参照

- **モック境界による自動単体テスト**: `tests/test_download_service.py` では `ydl_factory` に `FakeDownloader`、`executable_finder` にモック関数を注入し、オプション構築・進捗計算・URL マスキング・二重実行拒否・FFmpeg 不在検知を外部通信なしで検証する。
- **実機手動確認**: 実際の YouTube サーバー接続・FFmpeg 実変換・MP3 再生は [05_UIOperationDesign.md](05_UIOperationDesign.md) §8 の手動受入チェックリスト（9項目）で確認する。
- **YouTube 仕様変更時の対応**: 抽出失敗が継続する場合は `requirements.txt` の `yt-dlp` バージョン更新とテスト・手動確認を明示依頼に基づき実施する。

### 関連文書

- システム概要: [01_Overview.md](01_Overview.md)
- 要件定義書: [02_Requirements.md](02_Requirements.md)
- 基本設計書: [03_BasicDesign.md](03_BasicDesign.md)
- 詳細設計書: [04_DetailedDesign.md](04_DetailedDesign.md)
- UI操作設計書: [05_UIOperationDesign.md](05_UIOperationDesign.md)
