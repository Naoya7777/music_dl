# 文書索引

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-00 |
| 文書名 | 文書索引 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.1 |
| 最終更新日 | 2026-12-16 |
| 文書状態 | DRAFT |
| 根拠コミット | b819e7251b67bfaa0c04582e8bbc9379eb691bb0 |
| 管理責任者 | music_dl Maintainer |

## 文書一覧と正本

Music DL（`music_dl`）の要件・設計・操作・外部連携に関する標準ドキュメントは、以下の9ファイルで構成する。各情報は責務を持つ文書を正本として管理し、他文書では必要な概要と参照先のみを示す。なお、共通規格 `DN-DEV-STD 1.0.0` は本プロジェクトにおいて適用候補（`CANDIDATE`）であり、正式発効は Human の品質確認・承認を経て確定する。

| 文書ID | 文書名 | パス | 正本の範囲 |
| --- | --- | --- | --- |
| DOC-00 | 文書索引 | [00_DocumentIndex.md](00_DocumentIndex.md) | 標準9文書の一覧、閲覧順、適用規格候補、別保存資料の根拠 |
| DOC-01 | システム概要 | [01_Overview.md](01_Overview.md) | 目的、権利遵守原則、処理の流れ、スコープ境界、現状維持（機能凍結）方針 |
| DOC-02 | 要件定義書 | [02_Requirements.md](02_Requirements.md) | 機能要件（`FR-01`〜`FR-10`）、非機能要件（`NFR-01`〜`NFR-10`）、トレーサビリティ、実装差異 |
| DOC-03 | 基本設計書 | [03_BasicDesign.md](03_BasicDesign.md) | レイヤード構成（`src/ui` → `src/core`）、UI Queue パターン、排他制御、設定アトミック保存 |
| DOC-04 | 詳細設計書 | [04_DetailedDesign.md](04_DetailedDesign.md) | モジュール詳細、`settings.json` スキーマ、進捗計算式、入力検証・URL マスキング・テスト観点 |
| DOC-05 | UI操作設計書 | [05_UIOperationDesign.md](05_UIOperationDesign.md) | 画面構成（`UI-001`〜`UI-004`）、状態遷移、`run.ps1` 導入・操作手順、障害切り分け、手動受入9項目 |
| DOC-06 | 用語・定義集 | [06_Glossary.md](06_Glossary.md) | アプリケーション用語、外部ツール、画面状態（`READY`/`WORKING`/`DONE`/`CHECK`/`ERROR`）、識別子定義 |
| DOC-07 | 外部サービス・API連携設計書 | [07_ExternalIntegration.md](07_ExternalIntegration.md) | YouTube・`yt-dlp` SDK・FFmpeg・ローカル FS 連携契約、タイムアウト/再試行、テスト境界 |
| DOC-08 | システム概念図 | [08_SystemFlow.html](08_SystemFlow.html) | システム全体像・スレッド境界・処理シナリオのインタラクティブシステム図解（単一 HTML ビュー） |

開発の現在地、実装コード、共通規約の正本は各原本に置く。

- 現行の進捗・過去 Decision: [ProjectStatus](../.codex/ProjectStatus.md)
- 共通規約・制作指示（共通5文書）: `.agents/MasterPrompt.md`, `.agents/ParentAgent.md`, `.agents/ChildAgent.md`, `.agents/DocumentationRefresh.md`, `.agents/InteractiveHtmlDocumentation.md`
- プロジェクト固有運用手順・クイックスタート: [`.codex/AGENTS.md`](../.codex/AGENTS.md), [README](../README.md)
- 実装・テスト正本: `src/`, `tests/`, `run.ps1`, `pyproject.toml`

## 読み方

読者の目的と立場に応じた推奨閲覧順を示す。

| 想定読者 | 推奨する閲覧順 | 確認できる内容 |
| --- | --- | --- |
| 初めて関わる読者・利用者 | `08_SystemFlow.html` → `01_Overview.md` → `05_UIOperationDesign.md` | アプリの目的、権利遵守原則、`run.ps1` による導入・基本操作とトラブル対応 |
| PM・品質確認担当者 | `01_Overview.md` → `02_Requirements.md` → `05_UIOperationDesign.md` | `FR-01`〜`FR-10`、`NFR-01`〜`NFR-10`、既知の実装差異、手動受入試験9項目 |
| 開発・保守担当者 | `03_BasicDesign.md` → `04_DetailedDesign.md` → `07_ExternalIntegration.md` → `06_Glossary.md` | `ModernUI` / `DownloadService` / `ConfigManager` / `validation` の詳細契約と `yt-dlp`・FFmpeg 境界 |

## 更新来歴

### 適用規格版

| 項目 | 内容 |
| --- | --- |
| 適用候補規格 | `DN-DEV-STD 1.0.0`（正本: DevNexus `.agents/standards/README.md`・適用候補記録: [standard-adoption.json](standard-adoption.json)） |
| 準拠制作指示 | [ドキュメント整理・刷新指示 v9.1](../.agents/DocumentationRefresh.md)、[インタラクティブシステム図解制作指示 v3.1](../.agents/InteractiveHtmlDocumentation.md) |
| 適用状態 | `CANDIDATE`（標準9文書ゼロベース刷新候補。正式発効は Human の実物確認・承認後に確定） |

### 変更履歴

| 版 | 更新日 | 変更概要 | 根拠コミット |
| --- | --- | --- | --- |
| 0.1.0 | 2026-10-27 | 旧 v5.1 体系として 6 設計文書および生成物（`.docs/md/`, `.docs/html/`, `docs/`）を整備 | `29b82cec622c99e14e21dee7886012f0f3d2ab6e` |
| 1.0.0 | 2026-12-05 | 共通制作指示 v9.1 / v3.1 および品質見本に基づき標準9文書（`00`〜`08`）へゼロベース刷新し、旧原本・重複生成物を削除整理、`.docs/README.md` のマージ競合残骸を解消 | `8c97688eb405c24cdf308bdad82700307f8ee9be` |
| 1.0.1 | 2026-12-16 | 小型画面、単一動画の入力検証、同名ファイルの保護、終了予約と画面試験を反映 | `b819e72` |

### 別保存資料

標準9文書へ統合せず保持する管理資料を以下に示す。不要となった旧原本および重複生成物（`.docs/SystemOverview.md`, `.docs/ProjectContext.md`, `.docs/Architecture.md`, `.docs/UI_design.md`, `.docs/Glossary.md`, `.docs/ExternalIntegrations.md`, `.docs/md/*`, `.docs/html/*`, `.docs/document-site.json`, `docs/*`）は新9文書へ内容を移行のうえ削除済みであり、履歴は Git コミット `8c97688eb405c24cdf308bdad82700307f8ee9be` から復元できる。

| パス | 区分 | 保持理由 | 管理責任者 | 見直し条件 |
| --- | --- | --- | --- | --- |
| `.docs/standard-adoption.json` | 規格適用記録（候補） | `DN-DEV-STD 1.0.0` の適用候補状態・基準コミット・復旧先を記録 | music_dl Maintainer | 規格発効承認・改訂時 |
| `.docs/README.md` | 互換入口 | リポジトリ内の従来案内・双方向 GitHub ハンドオフ手順への入口を維持 | music_dl Maintainer | 入口統合判断時 |
| `.docs/semantic-validation.md` | 検証標準 | 新規 Work における意味的検証の共通標準案内 | music_dl Maintainer | 検証標準改訂時 |
