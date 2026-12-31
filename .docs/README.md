# Music DL ドキュメント索引（DN-DEV-STD 1.0.0 適用候補）

現行の正本ドキュメントは、共通開発ドキュメント規格（`DN-DEV-STD 1.0.0` / 適用候補 `CANDIDATE`）に基づく **標準9文書** です。全体の文書マップと保持方針は [00_DocumentIndex.md](00_DocumentIndex.md)、初めて全体像を把握する場合は [01_Overview.md](01_Overview.md) とインタラクティブ図解 [08_SystemFlow.html](08_SystemFlow.html) から参照してください。新規 Work の受入条件は [意味的検証標準](semantic-validation.md) を参照してください。

> **文書メタデータ**
>
> - **Standard**: `DN-DEV-STD 1.0.0`（適用候補: [standard-adoption.json](standard-adoption.json)）
> - **Updated**: `2026-12-16 JST`
> - **Baseline Commit**: `b819e7251b67bfaa0c04582e8bbc9379eb691bb0`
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

## GitHub開発報告と直接レビュー

[共通手順](operations/Reporting.md) ｜ [簡易](templates/BriefReport.md) ｜ [詳細](templates/DevelopmentReport.md) ｜ [独立レビュー](templates/IndependentReview.md) ｜ [Evidenceスキーマ](templates/Evidence.schema.json) ｜ [検査](templates/Test-Evidence.ps1) ｜ [反例試験](templates/Test-ReportCases.ps1)

1. Humanが方針を決め、ChatGPTのMarkdown指示書を承認して手動で親担当に渡す。既存のIssue・PRは追跡と統合に使う。
2. Codexが調査、実装、試験、測定、独立レビュー、修正と再検証を行う。詳細、Evidence、レビュー、ProjectStatusを承認範囲の差分とともにGitHubへ反映する。
3. Codexが所有者、可視性、対象枝、固定SHA、ファイル内容、リンクと機密除外を確認する。Windows版Codexは会話URL、指示本文、作業ID、既送信を照合し、ブラウザーから指示元へ要点と固定リンクだけを一度送り、送達を確認する。
4. ChatGPTが自身のGitHub接続で直接取得し、差分・テスト・数値・独立承認を確認して次の指示書を作る。取得失敗や未反映は原因、影響、完了範囲と必要な対応を伝える。

詳細は .docs/reports/、証跡は .docs/evidence/、独立レビューは .docs/reviews/ に作業ID-r01で保存する。形式は順にMarkdown、JSON、Markdown。判断は既存の決定記録または .docs/decisions/ に残す。修正は前回IDと指摘別の差分、再テスト・再レビューを添えて改訂番号を進め、前版を保持する。

本件の反映権限は報告文書と関連する検査資材に限定する。保護規程、claim、既存の品質Gate、統合条件、製品のpush制限を維持する。公開可能な情報だけを掲載する。利用者のURL、曲名、保存先、音声、非公開の案件名やリンクを含めない。
