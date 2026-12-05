# システム概要

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-01 |
| 文書名 | システム概要 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.0 |
| 最終更新日 | 2026-12-05 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 目的と背景

**Music DL（`music_dl`）** は、利用者が保存する権利または許諾を持つ YouTube の単一動画から音声を取得し、指定したビットレート（128 / 192 / 320 kbps）の MP3 ファイルとしてローカル PC に保存する Windows 向けデスクトップアプリケーションである。

コマンドラインから `yt-dlp` や `FFmpeg` のオプションを直接指定する運用は、非開発者にとって導入・操作の負担や入力ミスの原因となる。Music DL は「URL 入力・貼り付け」「音質選択」「保存先フォルダ指定」「進捗確認・詳細ログ表示」を単一の GUI ウィンドウへ集約し、ローカル完結で安全に MP3 保存を行える環境を提供する。

> **権利と利用規約に関する基本原則**
> 本アプリケーションは、利用者が著作権法・YouTube 利用規約・必要な許諾を確認したコンテンツのみを対象とする。DRM（デジタル著作権管理）の回避や権利判定の代行は一切行わない。

## 2. システムの価値と適用範囲

### 想定利用者と利用シーン

| 対象ロール | 主な利用シナリオ | 参照すべき主な文書 |
| --- | --- | --- |
| 一般利用者 | 権利・許諾を確認済みの単一動画 URL を入力し、音質（`128k` / `192k` / `320k`）と保存先フォルダを選んで MP3 を保存する。 | [05_UIOperationDesign.md](05_UIOperationDesign.md) |
| 導入・運用担当者 | Windows 環境への Python 3.14・FFmpeg 導入、`run.ps1` による初期セットアップ、エラー時の詳細ログによる一次切り分けを行う。 | [05_UIOperationDesign.md](05_UIOperationDesign.md), [07_ExternalIntegration.md](07_ExternalIntegration.md) |
| 開発・保守担当者 | GUI 層（`src/ui`）とコア層（`src/core`）の保守、`yt-dlp` / `customtkinter` の互換性確認、単体テスト・静的解析による品質維持を行う。 | [03_BasicDesign.md](03_BasicDesign.md), [04_DetailedDesign.md](04_DetailedDesign.md) |

## 3. 設計思想と特徴

### 対象範囲とスコープ境界

| 区分 | 内容 |
| --- | --- |
| 対象（In Scope） | YouTube 単一動画 URL の入力・貼り付け、最良音声ストリーム取得と MP3 変換（128 / 192 / 320 kbps）、保存先・音質のローカル保存（`settings.json`）、単一ジョブ排他制御、進捗バー・推定残り時間・画面内詳細ログ表示、`run.ps1` による自動環境準備・起動 |
| 対象外（Out of Scope） | プレイリストや複数 URL の一括取得、MP3 以外の出力形式、動画・字幕・サムネイル保存、メタデータ編集、一時停止・再開・途中キャンセル、ダウンロード履歴や永続ログファイルの保存、クラウド同期、DRM 回避、認証情報（Cookie / API キー）の保持 |

## 4. 主要機能と役割

Music DL は、画面表示・操作を担う **プレゼンテーション層（`src/ui`）** と、設定管理・入力検証・音声取得制御を担う **コア層（`src/core`）** を単一方向依存（`src/ui` → `src/core`）で分離したローカル完結型デスクトップ構成を採用している。

```mermaid
flowchart LR
    User["利用者"] --> GUI["ModernUI (CustomTkinter)<br/>src/ui/app_window.py"]
    ConfigFile[("settings.json")] <-->|"読込 / アトミック置換保存"| Config["ConfigManager<br/>src/core/config.py"]
    GUI <--> Config
    GUI -->|"URL・保存先・音質"| Val["入力検証<br/>src/core/validation.py"]
    Val -->|"検証済み要求"| Service["DownloadService (単一Worker)<br/>src/core/download_service.py"]
    Service -->|"オプション指定"| YtDlp["yt-dlp SDK"]
    YtDlp <-->|"HTTPS 音声取得"| YouTube["YouTube"]
    YtDlp -->|"MP3 変換"| FFmpeg["FFmpeg (PATH)"]
    FFmpeg -->|"MP3 出力"| Output[("保存先フォルダ<br/>(*.mp3)")]
    Service -->|"進捗・ログ・完了通知"| Queue["UI通知キュー (queue.Queue)"]
    Queue -->|"50ms周期ポーリング"| GUI
```

## 5. システム構成と処理の流れ

1. **起動と環境確認**: `run.ps1` が Python 3.14（`py`）と `ffmpeg` の存在を確認し、未準備時のみ `.venv` 作成と `requirements.txt` 導入を行って `python -m src.main` を起動する。起動時に `ConfigManager.load()` が `settings.json` を読み込み、`DownloadService.validate_environment()` が `PATH` 上の FFmpeg を確認する。
2. **入力と設定保存**: 利用者が単一動画 URL を入力（または貼り付け）し、必要に応じて音質・保存先を変更する。設定変更は `settings.json.tmp` への書き込み・`flush`・`os.fsync`・`Path.replace` でアトミックに保存される。
3. **開始前検証**: 開始ボタン押下時に、URL 形式・YouTube ドメイン・プレイリスト除外（`list` クエリ拒否）・保存先存在および書込権限（`os.W_OK`）・FFmpeg 可否を検証する。
4. **非同期取得と MP3 変換**: 排他ロック（`threading.Lock`）下で単一デーモンスレッド（`music-dl-worker`）を起動し、`yt-dlp` で音声を取得（進捗 `0.00`〜`0.94`）後、進捗 `0.95` で FFmpeg による MP3 変換を実行する。
5. **UI 通知と完了**: ワーカースレッドは GUI 部品を直接操作せず、`queue.Queue` を介してメインスレッド（50ms 周期ポーリング）へ進捗・ログ・完了（`1.00`）またはエラー（URL を `[URL]` へマスク）を通知する。

## 6. 開発・実装状況

観測時点は 2026-12-05 JST、確認基準コミットは `8c97688eb405c24cdf308bdad82700307f8ee9be` である。

| 領域 | 実装状態 | 状況と制約の概要 | 根拠 |
| --- | --- | --- | --- |
| GUI・コア機能・起動スクリプト | `IMPLEMENTED`（機能凍結・現状維持） | `ModernUI`, `Theme`, `DownloadService`, `ConfigManager`, `validation`, `run.ps1` はすべて実装済み。2026-10-16 承認パッチにより空文字・空白のみの保存先を `Path` 解釈前に拒否する改善も反映済み。 | `src/`, `run.ps1`, `.codex/ProjectStatus.md` |
| 自動単体テスト・静的解析 | `IMPLEMENTED`（CI 未構成） | `tests/` 配下に 3 ファイル（テスト関数定義 19 件、過去検証で pytest 32 ケース・Ruff・Black・Pyright 0 エラー確認済み）。GitHub Actions CI は未構成。 | `tests/`, `pyproject.toml`, `.codex/ProjectStatus.md` |
| 実 YouTube / 実 FFmpeg / GUI 手動検証 | `MANUAL_REQUIRED` | 自動テストでは外部通信・実 FFmpeg・GUI をモック化しているため、実動画の MP3 生成・再生および GUI 終了確認は手動受入対象。 | [05_UIOperationDesign.md](05_UIOperationDesign.md) §8 |
| 既知の制約・未解決事項 | `KNOWN_LIMITATION` | `/watch` 以外の YouTube パスは非空パスを広く通過させ `yt-dlp` 実行時に判定する許容差がある。また `pyproject.toml` の Black `target-version` は `py313`（実行基準は Python 3.14）。処理中強制終了時の未完成一時ファイル自動削除は保証しない。 | `src/core/validation.py`, `pyproject.toml` |

## 7. 今後の開発方針

本プロジェクトは主要機能の実装を完了しており、**機能凍結（現状維持）** を基本方針とする。

1. **原則現状維持**: 一時停止・キャンセル、プレイリスト対応、永続ログファイル等の機能拡張は行わない。
2. **最小限の保守対応**: YouTube / `yt-dlp` の仕様変更への追従や重大な不具合対応が必要な場合のみ、明示依頼に基づき最小範囲で対応する。
3. **ドキュメントと実装の整合維持**: 仕様・依存バージョン・検証結果に変更が生じた場合は、標準9文書と `.codex/ProjectStatus.md` を同期更新する。

## 8. 関連文書・根拠

### 関連標準文書

| 文書ID | 文書名 | 参照先 | 主な記載内容 |
| --- | --- | --- | --- |
| DOC-00 | 文書索引 | [00_DocumentIndex.md](00_DocumentIndex.md) | 文書一覧、閲覧順、適用規格候補、保持資料の根拠 |
| DOC-02 | 要件定義書 | [02_Requirements.md](02_Requirements.md) | `FR-01`〜`FR-10`、`NFR-01`〜`NFR-10`、トレーサビリティ、実装差異 |
| DOC-03 | 基本設計書 | [03_BasicDesign.md](03_BasicDesign.md) | レイヤード構成、スレッド・UI Queue 境界、排他・アトミック保存設計 |
| DOC-04 | 詳細設計書 | [04_DetailedDesign.md](04_DetailedDesign.md) | モジュール詳細、`settings.json` スキーマ、進捗計算式、例外・テスト観点 |
| DOC-05 | UI操作設計書 | [05_UIOperationDesign.md](05_UIOperationDesign.md) | `UI-001`〜`UI-004`、状態遷移、`run.ps1` 手順、障害対応、手動受入9項目 |
| DOC-06 | 用語・定義集 | [06_Glossary.md](06_Glossary.md) | ドメイン・外部ツール・UI 状態・識別子の統一定義 |
| DOC-07 | 外部サービス・API連携設計書 | [07_ExternalIntegration.md](07_ExternalIntegration.md) | YouTube・`yt-dlp`・FFmpeg・ローカル FS 契約とタイムアウト・再試行仕様 |
| DOC-08 | システム概念図 | [08_SystemFlow.html](08_SystemFlow.html) | 全体構成・スレッド境界・処理シナリオのインタラクティブ図解 |

### 出典・一次根拠

- リポジトリ正本: `music_dl` コミット `8c97688eb405c24cdf308bdad82700307f8ee9be`
- 現行状態・過去 Decision: [ProjectStatus](../.codex/ProjectStatus.md)
- プロジェクト固有手順: [`.codex/AGENTS.md`](../.codex/AGENTS.md)
- クイックスタート: [README](../README.md)
