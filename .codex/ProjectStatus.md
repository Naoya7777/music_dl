# music_dl Project Status

Updated: 2026-12-16 JST. Baseline: `94a38e5`. Current HEAD/index/worktree: query Git.

## Current Phase

現状維持。動画1本の入力から保存完了までを修正。デスクトップ起動と保存設定を維持。

## Current Work

開始時の URL 検証を DownloadService に集約。変換結果が指定先直下の空でない MP3 1件の場合のみ成功。README と画面見出しを短縮。

## Blockers

実画面・実 YouTube・FFmpeg 変換・再生は未確認。既存同名ファイルと新規生成の区別、音声の復号は判定しない。Black の対象は py313。標準文書は引き続き CANDIDATE。

## Next Task

許諾確認済み動画の指定と実行指示がある場合に [手動受入](../.docs/05_UIOperationDesign.md) を実施。

## Verification

既存 .venv、個別の一時ディレクトリで pytest 32 → 58 件合格。Ruff、Black、Pyright 合格。対象外8例の通過 8 → 0、保存結果なし4例の成功 4 → 0。模擬画面操作4例、固定シード1216で合成した動画ID 100件と過長100件を確認。独立静的レビュー指摘を修正し再確認済み。トークン使用量 UNKNOWN。

## Last Decision

DevNexus 9353c935b396e6ff5b03bdbb8e6d349fb5f475c2のAPPROVED Decision。Work music-directory-review-transport-recovery-fe1c2a3d68fb481dbe504af0dead5168、patch SHA-256 1248ec36258e1d34fc94d006e10b57ddafd4d76a0f629b8fafca0631223e7cb3。

- [Source 1](../.docs/02_Requirements.md)
- [Source 2](../.docs/03_BasicDesign.md)
- [Source 3](../../DevNexus/.docs/evidence/music-directory-recovery-20261016/validated/decision.json)
- [Source 4](../../DevNexus/.docs/evidence/music-directory-recovery-20261016/README.md)

## History

[変更前の全文・過去Decision/証跡](ProjectStatus.history-20261017.md)は同じ深さでバイト保存。通常Contextへ全文投入しない。

[今回の移行・検証記録](../.docs/README.md)。
