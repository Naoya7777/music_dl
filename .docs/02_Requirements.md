# 要件定義書

| 項目 | 値 |
| --- | --- |
| 文書ID | DOC-02 |
| 文書名 | 要件定義書 |
| 対象プロジェクト | music_dl |
| 版 | 1.0.0 |
| 最終更新日 | 2026-12-05 |
| 文書状態 | DRAFT |
| 根拠コミット | 8c97688eb405c24cdf308bdad82700307f8ee9be |
| 管理責任者 | music_dl Maintainer |

## 1. 目的と適用範囲

本書は、Windows 向け YouTube 単一動画音声抽出ツール Music DL（`music_dl`）が満たすべき機能要件（`FR-01`〜`FR-10`）、非機能要件（`NFR-01`〜`NFR-10`）、制約条件、受入基準、および既知の実装差異を定義する。

## 2. 利用者と利用シナリオ

### 想定利用者

- **一般利用者**: 権利・許諾を確認済みの単一動画 URL から希望ビットレートの MP3 を保存する。
- **導入・運用担当者**: Windows 環境で Python 3.14・FFmpeg を準備し、`run.ps1` で起動およびログ確認を行う。
- **開発・保守担当者**: GUI 層・コア層の品質維持と `yt-dlp` 互換確認を行う。

## 3. 業務・運用要件

### 設計・運用の5原則

1. **権利と法令の遵守**: 著作権、YouTube 利用規約、必要な許諾を利用者自身が確認したコンテンツのみを対象とし、DRM 回避や権利判定代行を行わない。
2. **境界での事前検証**: URL、保存先フォルダ、音質設定、外部プログラム（FFmpeg）を処理開始前に検証する。
3. **UI 応答性の維持**: ネットワーク取得と音声変換をバックグラウンドスレッドへ分離し、GUI イベントループをブロックしない。
4. **設定の破損防止**: 設定ファイルの読み書きは型検証とアトミック置換を組み合わせ、途中終了による破損を防ぐ。
5. **プライバシー保護**: 認証情報・履歴・永続ログを保存せず、エラーログ出力時には URL を `[URL]` へマスクする。

### 動作環境の前提

- **OS**: Windows（PowerShell および GUI 表示が可能な環境）
- **Python**: Python 3.14 および Python Launcher（`py` コマンド）
- **外部プログラム**: `ffmpeg.exe` が環境変数 `PATH` に登録され実行可能であること
- **必須パッケージ**: `customtkinter==5.2.2`, `yt-dlp==2026.3.17`（`requirements.txt` 固定）
- **保存先条件**: 指定フォルダが存在し、書き込み権限と十分な空き容量があること

## 4. 機能要件

| 要件ID | 要件名 | 受入条件 | 優先度 | 実装・検証状況 | 参照先 |
| --- | --- | --- | --- | --- | --- |
| FR-01 | 単一動画 URL の入力 | URL 入力欄への手入力および「貼り付け」ボタンによるクリップボード貼り付けの両方が利用できること。 | 必須 | 実装済（単体検証済） | `src/ui/app_window.py`, `tests/test_validation.py` |
| FR-02 | 音声取得と MP3 変換 | 有効な YouTube 単一動画 URL から音声を取得し、指定保存先に再生可能な MP3 ファイルを生成できること。 | 必須 | 実装済（モック単体検証済・実動画再生は手動受入） | `src/core/download_service.py`, `tests/test_download_service.py` |
| FR-03 | 音声ビットレート選択 | `128` / `192` / `320` kbps の3段階から音質を選択でき、FFmpeg 変換設定（`preferredquality`）へ反映されること。 | 必須 | 実装済（単体検証済） | `src/core/config.py`, `src/core/download_service.py` |
| FR-04 | 保存先フォルダの選択 | フォルダ選択ダイアログから、存在し書き込み可能な保存先ディレクトリを指定できること。 | 必須 | 実装済（単体検証済） | `src/ui/app_window.py`, `src/core/validation.py` |
| FR-05 | 設定の永続化と復元 | 選択した保存先フォルダとビットレートを `settings.json` に保存し、次回起動時に自動復元できること。 | 必須 | 実装済（単体検証済） | `src/core/config.py`, `tests/test_config.py` |
| FR-06 | 処理状況とログの表示 | `READY` / `WORKING` / `DONE` / `CHECK` / `ERROR` の状態、進捗バー、および画面内詳細ログを表示できること。 | 必須 | 実装済（単体検証済） | `src/ui/app_window.py`, [05_UIOperationDesign.md](05_UIOperationDesign.md) |
| FR-07 | 重複実行の防止 | ダウンロード・変換処理の実行中は 2 件目の処理開始を拒否し、入力・開始操作を無効化すること。 | 必須 | 実装済（単体検証済） | `src/core/download_service.py` (`is_running`) |
| FR-08 | 不正入力・対象外の拒否 | 空 URL、YouTube 以外のドメイン、`list` パラメータを含むプレイリスト URL、空文字/空白のみ/存在しない/書き込み不可の保存先を開始前に拒否すること。 | 必須 | 一部実装差異あり（§8 参照） | `src/core/validation.py`, `tests/test_validation.py` |
| FR-09 | 単一スクリプト起動 | `run.ps1` の実行により、Python/FFmpeg 確認、`.venv` 作成、依存導入を経てアプリを起動できること。 | 必須 | 実装済（手動確認対象） | `run.ps1`, `src/main.py` |
| FR-10 | FFmpeg 不在時の事前通知 | FFmpeg が `PATH` 上に見つからない場合、画面に理由を表示してダウンロード開始を防止すること。 | 必須 | 実装済（単体検証済） | `src/core/download_service.py` (`validate_environment`) |

## 5. 非機能要件

| 要件ID | 分類 | 要件・判断基準 | 確認方法 | 実装・検証状況 |
| --- | --- | --- | --- | --- |
| NFR-01 | 対応環境 | Windows および Python 3.14 を基準環境として動作すること。 | ローカル単体テスト・静的解析 | Python 3.14 で単体テスト・静的解析通過済 |
| NFR-02 | UI 応答性 | 取得・変換をワーカースレッドへ分離し、`queue.Queue` 経由の非同期更新（50ms 周期）により画面フリーズを防ぐこと。 | コード確認・手動受入試験 | 実装済 |
| NFR-03 | 入力境界の安全性 | URL・保存先・FFmpeg を境界で検証し、API キーや Cookie 等の秘密情報を設定・ログに保持しないこと。 | 単体テスト・コード確認 | 実装済（URL 厳密性は §8 参照） |
| NFR-04 | 設定データ整合性 | `settings.json` 保存時は一時ファイル書込・`flush`・`os.fsync` 後に `Path.replace` でアトミック置換し、破損時は既定値へフォールバックすること。 | `tests/test_config.py` | 実装済（単体検証済） |
| NFR-05 | 通信タイムアウト・再試行 | `yt-dlp` に対し `socket_timeout=30` 秒、`retries=3`、`fragment_retries=3` を設定すること。 | `tests/test_download_service.py` | 実装済（単体検証済） |
| NFR-06 | 保守性・責務分離 | `src/ui` → `src/core` の単一方向依存を保ち、Ruff / Black / Pyright 検査を通過すること。 | 静的解析ツール | 実装済（静的検査通過済） |
| NFR-07 | プライバシー保護 | 独自のテレメトリ送信を行わず、エラーメッセージ内の HTTP/HTTPS URL を `[URL]` に置換してログ出力すること。 | `tests/test_download_service.py` | 実装済（単体検証済） |
| NFR-08 | 運用観測性 | 画面内の詳細ログパネル（メモリ内保持）により、環境確認・設定変更・処理開始・完了・エラー原因を確認できること。 | 手動確認・コード確認 | 実装済 |
| NFR-09 | アクセシビリティ | ダークテーマの配色管理、基本ショートカット（`Enter` 開始、`Ctrl+L` URL フォーカス）、色とテキストの併用を行うこと。 | UI 設計・手動確認 | 基本実装済（厳密な WCAG 基準は未設定） |
| NFR-10 | 性能目標 | 外部回線速度と動画長に依存するため、アプリ固有の固定処理時間 SLA は設けない。 | 対象外 | 対象外（未設定） |

## 6. 制約・前提条件

- **外部依存境界**: YouTube（HTTPS）、`yt-dlp` SDK、`ffmpeg.exe`（`PATH`）、ローカルファイルシステム（`settings.json` と出力先フォルダ）のみと連携する。詳細は [07_ExternalIntegration.md](07_ExternalIntegration.md) を正本とする。
- **運用・保守方針**: 主要機能は完成しており、機能凍結（現状維持）とする。新規機能追加は行わず、外部仕様変更や重大不具合発生時のみ最小限の修正を行う。

### 対象外事項

- プレイリストおよび複数 URL の一括ダウンロード
- MP3 以外の音声フォーマット出力、動画・字幕・サムネイル保存、ID3 タグ編集
- ダウンロードの一時停止・再開・途中キャンセル、強制終了時の部分ファイル自動削除
- ダウンロード履歴の永続化、永続ログファイル出力、クラウド同期、DRM 回避

## 7. 受入条件・検証方法

| 基準ID | 受入条件 | 検証手段 | 状態 |
| --- | --- | --- | --- |
| AC-01 | 自動単体テスト（`pytest`）および静的検査（`ruff check`, `black --check`, `pyright`）が全件通過すること。 | `.venv\Scripts\python.exe` による自動実行 | 過去検証通過済（2026-10-16、CI 未構成） |
| AC-02 | 権利確認済みの短い動画を用いて、[05_UIOperationDesign.md](05_UIOperationDesign.md) §8 の手動受入試験9項目（起動、設定復元、MP3 生成・再生、UI 応答、不正入力拒否、終了確認、FFmpeg 不在、URL マスク）を満たすこと。 | 手動実機検証 | 手動確認対象 |

## 8. 未決事項・参照

### 既知の実装差異・未解決事項

| 項目 | 現行実装の挙動 | 影響と扱い |
| --- | --- | --- |
| URL 形式検証の許容範囲（`FR-08`） | `validate_youtube_url()` は `/watch` パスの場合に非空の `v` クエリを必須とする一方、それ以外のパス（`/shorts/...` やチャンネルページ等）では非空パスであれば通過させる。 | 動画以外の YouTube ページ URL は `yt-dlp` 実行段階でエラーとなる。現状維持方針のもと既知の仕様差異として管理する。 |
| `pyproject.toml` の Black 対象バージョン差異 | `pyproject.toml` で Black は `target-version = ["py313"]`、Ruff/Pyright は `py314` を指定している。 | 実行基準は Python 3.14 であり、差分は `.codex/ProjectStatus.md` で未解決事項として管理する。 |
| `run.ps1` の既存 `.venv` 再利用 | `.venv` が存在し `customtkinter` と `yt_dlp` がインポート可能な場合、Python マイナー版や固定バージョンの厳密一致を再検査しない。 | 環境不整合が疑われる場合は `.venv` を削除して再作成する。 |

### 参照

- システム概要: [01_Overview.md](01_Overview.md)
- 基本設計書: [03_BasicDesign.md](03_BasicDesign.md)
- 詳細設計書: [04_DetailedDesign.md](04_DetailedDesign.md)
- UI操作設計書: [05_UIOperationDesign.md](05_UIOperationDesign.md)
- 外部サービス・API連携設計書: [07_ExternalIntegration.md](07_ExternalIntegration.md)
- 現行進捗・過去 Decision: [ProjectStatus](../.codex/ProjectStatus.md)
