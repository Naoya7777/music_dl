# 用語・定義集

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-06 |
| 文書名 | 用語・定義集 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.0 |
| 最終更新日 | 2026-12-05 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 文書の目的・適用範囲

本書は、Music DL（`music_dl`）の標準9文書、ソースコード、設定ファイル、および GUI 画面で使用する用語・状態・識別子・非推奨表現の統一定義を定める。

## 2. 用語一覧

### ドメイン用語

| 用語 | コード・設定上の識別子 | 定義 |
| --- | --- | --- |
| Music DL | `music_dl` | 権利・許諾を確認済みの YouTube 単一動画から音声を取得し、MP3 として保存する Windows デスクトップアプリ。 |
| 単一動画 URL | `url` | プレイリスト指定（`list` クエリパラメータ）を含まない、1 本の YouTube 動画を指す HTTP/HTTPS URL。 |
| 保存先フォルダ | `save_dir` | 変換後の MP3 ファイルを出力するローカルディレクトリ。既定値は `<ユーザーホーム>\Downloads`。 |
| 音声ビットレート | `bitrate` | MP3 変換時の音質（kbps）。`SUPPORTED_BITRATES`（`"128"`, `"192"`, `"320"`）から選択。画面表記は `128k` / `192k` / `320k`。 |
| 設定ファイル | `settings.json` | `save_dir` と `bitrate` を UTF-8 JSON で作業ディレクトリに永続化するファイル。 |
| アトミック置換保存 | `Path.replace` | 一時ファイル `settings.json.tmp` へ書込・`flush`・`os.fsync` 後に本番ファイルと置換し、途中終了による破損を防ぐ手法。 |
| DRM | Digital Rights Management | デジタル著作権管理。Music DL は DRM 回避や権利判定代行を一切行わない。 |

### システム・アーキテクチャ用語

| 用語 | 識別子 / 実装箇所 | 定義 |
| --- | --- | --- |
| `ModernUI` | `src/ui/app_window.py` | CustomTkinter でメインウィンドウ・進捗バー・詳細ログパネルを構築・制御する GUI クラス。 |
| `DownloadService` | `src/core/download_service.py` | 環境検証、`yt-dlp` オプション構築、単一ワーカースレッド管理、排他ロックを担うサービスクラス。 |
| ワーカースレッド | `music-dl-worker` | GUI フリーズ防止のためバックグラウンドで音声取得と MP3 変換を実行するデーモンスレッド（`daemon=True`）。 |
| UI 通知キュー | `_ui_queue` (`queue.Queue`) | ワーカースレッドから GUI メインスレッドへ進捗・ログ・完了イベントを安全に受け渡すスレッド間キュー（50ms 周期ポーリング）。 |
| `yt-dlp` | `yt_dlp.YoutubeDL` | YouTube から動画情報・音声ストリームを取得し、後処理で FFmpeg を呼び出す Python ライブラリ（`2026.3.17` 固定）。 |
| FFmpeg | `ffmpeg` (`PATH`) | 音声ストリームを MP3 へエンコードする外部コマンドライン実行ファイル。 |
| 起動スクリプト | `run.ps1` | Python 3.14・FFmpeg 確認、`.venv` 構築、依存導入、アプリ起動を一括実行する PowerShell スクリプト。 |
| URL マスキング | `_safe_error_message()` | プライバシー保護のため、例外メッセージ中の `http://` / `https://` URL を `[URL]` へ置換する処理。 |

## 3. 略語・識別子

| プレフィックス / 略語 | 意味 | 例 |
| --- | --- | --- |
| `FR-xx` | 機能要件（Functional Requirement） | `FR-01`〜`FR-10` |
| `NFR-xx` | 非機能要件（Non-Functional Requirement） | `NFR-01`〜`NFR-10` |
| `UI-xxx` | 画面・主要ダイアログ要素 | `UI-001`〜`UI-004` |
| `AC-xx` | 受入基準（Acceptance Criteria） | `AC-01`, `AC-02` |
| `DOC-xx` | 標準9文書の文書ID | `DOC-00`〜`DOC-08` |

## 4. 状態・区分の定義

| 状態 | 表示・適用箇所 | 意味 |
| --- | --- | --- |
| `READY` | UI ステータスバッジ | 入力待ちの初期待機状態（進捗 `0.00`）。 |
| `WORKING` | UI ステータスバッジ | 音声取得中（`0.00`〜`0.94`）または MP3 変換中（`0.95`）。新規操作はすべてロック。 |
| `DONE` | UI ステータスバッジ | MP3 変換・保存の正常完了状態（`1.00`）。 |
| `CHECK` | UI ステータスバッジ | クリップボード空など、利用者の確認・再操作を促す注意状態。 |
| `ERROR` | UI ステータスバッジ | 入力検証失敗、FFmpeg 不在、設定保存失敗、取得・変換失敗を示すエラー状態。 |

## 5. 命名規則

- **モジュール・関数**: Python 標準の `snake_case`（例: `validate_youtube_url`, `_safe_error_message`）。
- **クラス**: `PascalCase`（例: `ModernUI`, `DownloadService`, `ConfigManager`）。
- **設定キー**: `settings.json` は `snake_case`（`save_dir`, `bitrate`）。

## 6. 類義語・非推奨表現

| 非推奨表現 | 推奨表現 | 理由 |
| --- | --- | --- |
| 動画ダウンローダー / プレイリスト一括保存 | 単一動画音声抽出（MP3 保存）アプリ | 動画ファイル保存やプレイリスト一括取得は対象外（Out of Scope）であるため。 |
| キャンセル対応 / バックグラウンド常駐 | 途中キャンセル非対応・デーモンスレッド実行 | 実装事実（途中キャンセルなし、強制終了時の部分ファイル削除非保証）と乖離させないため。 |
| CI 合格済み | ローカル単体テスト・静的解析通過済（CI 未構成） | GitHub Actions ワークフローが未構成である事実を正確に伝えるため。 |

## 7. 用語変更・整合ルール

- 新規用語・状態を追加または変更する場合は、まず本書を更新し、コード・テスト・標準9文書全体で表記を統一する。

## 8. 参照

- 文書索引: [00_DocumentIndex.md](00_DocumentIndex.md)
- システム概要: [01_Overview.md](01_Overview.md)
- 要件定義書: [02_Requirements.md](02_Requirements.md)
- 詳細設計書: [04_DetailedDesign.md](04_DetailedDesign.md)
- UI操作設計書: [05_UIOperationDesign.md](05_UIOperationDesign.md)
