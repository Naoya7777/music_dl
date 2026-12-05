# Music DL ドキュメント索引（DN-DEV-STD 1.0.0 適用候補）

現行の正本ドキュメントは、共通開発ドキュメント規格（`DN-DEV-STD 1.0.0` / 適用候補 `CANDIDATE`）に基づく **標準9文書** です。全体の文書マップと保持方針は [00_DocumentIndex.md](00_DocumentIndex.md)、初めて全体像を把握する場合は [01_Overview.md](01_Overview.md) とインタラクティブ図解 [08_SystemFlow.html](08_SystemFlow.html) から参照してください。新規 Work の受入条件は [意味的検証標準](semantic-validation.md) を参照してください。

> **文書メタデータ**
>
> - **Standard**: `DN-DEV-STD 1.0.0`（適用候補: [standard-adoption.json](standard-adoption.json)）
> - **Updated**: `2026-12-05 JST`
> - **Baseline Commit**: `8c97688eb405c24cdf308bdad82700307f8ee9be`
> - **Status**: 適用候補（`CANDIDATE` — 正式発効は Human 承認待ち）

本書は、YouTube の単一動画から音声を取得して MP3 として保存する Windows デスクトップアプリケーション **Music DL（`music_dl`）** の公式ドキュメント体系（`.docs/`）の案内窓口です。

---

## 1. 標準9文書と読む順序

| 順序 | 文書名 | 対象読者 | 主な内容 |
| :---: | :--- | :--- | :--- |
| 0 | [00_DocumentIndex.md](00_DocumentIndex.md) | 全員 | 標準9文書の一覧、閲覧順、適用規格候補、別保存資料の根拠 |
| 1 | [01_Overview.md](01_Overview.md) | 全員 | システムの目的、権利遵守原則、処理の流れ、スコープ境界、現状維持方針 |
| 2 | [02_Requirements.md](02_Requirements.md) | PM・開発者・QA | 機能要件（`FR-01`〜`FR-10`）、非機能要件（`NFR-01`〜`NFR-10`）、実装差異 |
| 3 | [03_BasicDesign.md](03_BasicDesign.md) | アーキテクト・開発者 | レイヤード構成（`src/ui` → `src/core`）、UI Queue、排他制御、アトミック保存 |
| 4 | [04_DetailedDesign.md](04_DetailedDesign.md) | 開発者・保守担当者 | モジュール詳細、`settings.json` スキーマ、進捗計算式、例外・URL マスキング |
| 5 | [05_UIOperationDesign.md](05_UIOperationDesign.md) | 利用者・運用担当者・開発者 | 画面構成（`UI-001`〜`UI-004`）、5状態遷移、`run.ps1` 手順、障害対応、手動受入9項目 |
| 6 | [06_Glossary.md](06_Glossary.md) | 全員 | アプリケーション用語、外部ツール、画面状態、識別子定義 |
| 7 | [07_ExternalIntegration.md](07_ExternalIntegration.md) | 開発者・運用担当者 | YouTube・`yt-dlp`・FFmpeg・ローカル FS 連携契約、タイムアウト・再試行 |
| 8 | [08_SystemFlow.html](08_SystemFlow.html) | 全員 | 全体構成・スレッド境界・3シナリオ再生のインタラクティブシステム図解 |

---

## 2. 関連するリポジトリ内規約・管理ファイル

- [AGENTS.md](../AGENTS.md) / [.codex/AGENTS.md](../.codex/AGENTS.md)：開発エージェント向け作業規約
- [.agents/MasterPrompt.md](../.agents/MasterPrompt.md)：共通ガバナンス・品質基準
- [.codex/ProjectStatus.md](../.codex/ProjectStatus.md)：プロジェクトの現在地・検証記録
- [README.md](../README.md)：リポジトリルートのクイックスタート案内

## ChatGPTとCodexのGitHubハンドオフ

- **ChatGPT → Codex**。既存のGitHub Issue/PRに目標と背景、対象repo・ブランチ・基準HEAD、変更範囲、優先順位、受入・レビュー・停止条件、認可済み範囲を記録する。Codexチャットでは目標1文、恒久URL、優先順位、最初の作業、停止条件を伝える。
- **Codex → ChatGPT**。同じIssue/PRに変更SHA、検証結果、CIと独立レビューの実績、未確認事項、必要なHuman判断を残し、検証証拠はProjectのGitで追跡できるようにする。チャットでは結論、主な結果、固定URL、重大な停止、必要なHuman判断を伝える。受信側は対象SHAとEvidenceを照合する。
- GitHubへの投稿後はCodexチャットまたは既存の認可済みCoordinator経路から起動する。Projectの保護規約・claim・Gateを適用する。公開記録には機密を含めず、GitHubを参照・更新できない場合は制約と許可済みのローカル記録の参照先を伝える。
