# music_dl Project Status

## GitHub開発報告（2026-12-31 JST）

Humanが指示書を手渡し、Codexが検証・独立レビュー後に詳細、Evidence、レビューをGitHubへ残す。Windows版から指示元へ要点と固定SHAのリンクを一度だけ送り、ChatGPTが直接取得・評価して次の指示書を作る。修正時も同様。製品の進捗、運転・承認条件は従来どおり。 [報告手順・書式](../.docs/README.md)

Updated: 2026-12-16 JST. Baseline: `b819e72`. Current HEAD/index/worktree: query Git.

## Current Phase

2026-12-16 に利用者が現行版の完成を了承。開発を終了し、現状維持とする。

## Current Work

初期画面を 500×300 に縮小。設定は折りたたみ、左下から保存先を開く。専用一時フォルダで変換結果を確認し、同名なら連番で保存。終了予約時は保存成功後に閉じ、失敗時は入力とエラー詳細を残す。

## Blockers

実 YouTube・実 FFmpeg 変換・再生は未確認。強制終了・ロック時は一時フォルダが残る場合あり。Black の対象は py313。標準文書は引き続き CANDIDATE。

## Next Task

予定なし。実音声の確認手順は [UI操作設計書](../.docs/05_UIOperationDesign.md) に記載。

## Verification

- 既存 .venv、個別の一時ディレクトリで pytest 59 件、Ruff、Black、Pyright 合格。[同名保存の回帰試験](../tests/test_download_service.py) でテキスト3件の内容を保持。
- [個別の画面試験](../tests/gui_smoke.py) 1件合格。125%の部品拡大、設定保存、失敗後の再試行、終了確認、保存先起動の呼出を確認。外部取得・変換、フォルダ起動は代替。別途、模擬成功後の自動終了、実ショートカット起動・通常終了を確認。
- 独立静的レビュー指摘を修正し再確認。Markdownリンク63件・固定章・HTML内スクリプト構文確認。トークン使用量 UNKNOWN。

## Last Decision

2026-12-16 に利用者が「これで完成でOKです」と確認。実音声の未検証事項は上記のとおり。

## History

2026-10-16 の保存先検証に関する DevNexus 9353c935b396e6ff5b03bdbb8e6d349fb5f475c2のAPPROVED Decision。Work music-directory-review-transport-recovery-fe1c2a3d68fb481dbe504af0dead5168、patch SHA-256 1248ec36258e1d34fc94d006e10b57ddafd4d76a0f629b8fafca0631223e7cb3。

- [Source 1](../.docs/02_Requirements.md)
- [Source 2](../.docs/03_BasicDesign.md)
- [Source 3](../../DevNexus/.docs/evidence/music-directory-recovery-20261016/validated/decision.json)
- [Source 4](../../DevNexus/.docs/evidence/music-directory-recovery-20261016/README.md)

[変更前の全文・過去Decision/証跡](ProjectStatus.history-20261017.md)は同じ深さでバイト保存。通常Contextへ全文投入しない。

[文書索引と変更履歴](../.docs/00_DocumentIndex.md)。
