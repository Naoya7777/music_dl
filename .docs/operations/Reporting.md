# GitHub開発報告と直接レビュー

2026-12-31 JST 適用。通常の開発報告と修正報告では、GitHubの承認済みコミットを正本とする。Issue・PRは追跡と統合に使い、既存の必須記録を続ける。従来のチャットへの全文転記は終了する。過去の報告、監査原本、実行時の配送契約は維持する。

## 指示から次の判断まで

1. Humanが開発方針を決める。
2. ChatGPTが設計、対象、受入条件、停止条件、指示元を含むコピー可能なMarkdown指示書を作る。
3. Humanが範囲を承認し、手動で開発の親担当に渡す。運用条件の最終判断はHumanに残る。
4. CodexがGit、固有規程、進行中の差分を照合し、調査・実装・試験・測定を行う。別担当が同一版を独立レビューし、修正後は影響範囲を再検証・再レビューする。
5. Codexが下記の詳細、Evidence、レビュー、現在地を整合させる。自己確認を独立承認に数えない。
6. 承認されたコード、テスト、設計、要件、選定記録、報告資料だけを個別に指定し、既存のclaim、Gate、レビュー、統合手順を守って反映する。文書の承認から製品push、既定枝統合、運転権限は生じない。
7. CodexがGitHubから固定版を読み戻す。失敗時は反映済みとしない。
8. Windows版Codexが下記の送信照合を行い、ブラウザーで指示元へ簡易報告する。
9. ChatGPTは受領後に自身のGitHub接続から各固定SHAを取得する。取得可否をCodex側の結果と別に記録し、失敗時は不足した権限・対象を示し該当判定を保留する。
10. ChatGPTは詳細、原資料の参照範囲、差分、テスト、コード、数値と分母、独立承認版を照合し、進捗・問題・改善方針を判断する。
11. ChatGPTが次の方針と指示書を作り、Humanへ戻す。

## 作成先と改訂

[詳細](../templates/DevelopmentReport.md)、[独立レビュー](../templates/IndependentReview.md)、[簡易報告](../templates/BriefReport.md)、[Evidenceスキーマ](../templates/Evidence.schema.json)、[検査](../templates/Test-Evidence.ps1)を使う。各リポジトリで作業IDを一意にし、報告IDは作業IDに連番を付けた「作業ID-r01」とする。

- .docs/reports/ と .docs/reviews/ に報告ID.md、.docs/evidence/ に報告ID.json を置く。.codex/ProjectStatus.md に現在地、進捗の根拠、未解決、次の一件と報告参照を残す。設計判断は .docs/decisions/、手順は .docs/operations/ に置く。既存の同等先を優先し、最初の記録時に作る。
- 修正は作業IDを維持してr02以降を追加する。前版IDと固定リンク、指摘IDごとの対応、前後差分、再テスト、再レビューを残す。前版を削除・上書きせず新しい固定URLで再報告する。
- 新規案件の開始時に親担当が本手順とテンプレートの承認済み版をSHA固定で索引、運用、ProjectStatusから参照し、固有評価・保存先・承認境界を記す。初回に正常・異常例を検査する。公開案件は公開可能な汎用書式だけを配置し、非公開の名称、URL、原本を掲載しない。

## 数値とEvidence

各値に単位、集計期間、分母、条件、根拠を付す。MEASURED は実測、SYNTHETIC は合成、ESTIMATED は推計、NOT_VERIFIED は未検証、UNKNOWN は不明、NOT_APPLICABLE は対象外（理由必須）。未測定をゼロにせず、トークンは実測またはUNKNOWNで合否に使わない。集計できない試験数は推測せず、検査した試験群を明示し、未実施を別記する。

秘密・個人情報の原本は除外する。大容量データは集計、取得条件、論理ID、SHA-256、再現手順だけを残す。ローカル限定の原本はChatGPTから直接参照できない。evidence_hashes は対象版のファイルパス等をキー、原バイトのSHA-256を値にし、自己参照を避ける。原本のハッシュ再計算と報告の数値照合は別途行う。

PowerShell 7.4以降で、取得したテンプレートのディレクトリを指定して初版から改訂順に検査する。ID、重複、前版、時刻、件数を照合し、指標の単位・許容範囲は案件の固定評価で確認する。[反例試験](../templates/Test-ReportCases.ps1)に -Evidence で初版JSONを渡し、改訂の正常例と11の異常例を検査できる。従来形式の記録は当時の契約で読む。既存Gateの判定は変えない。

~~~powershell
& "$templates/Test-Evidence.ps1" -Path @(".docs/evidence/TASK-r01.json", ".docs/evidence/TASK-r02.json")
~~~

## 固定参照と読戻し

Base は開始版、実装SHAは変更本体、Tested は検証したコミット。独立承認の対象ツリーを git rev-parse 'TESTED^{tree}' と照合する。報告格納後にReport SHAと最終リモートHEAD（対象枝）を別々に取得し、簡易報告に記す。自身のSHAを本文に入れない。

- GitHubのリポジトリURLに /blob/{Report SHA}/{リポジトリ相対パス} を連結し、詳細・Evidence・レビュー・ProjectStatusの4本を示す。
- 実装と検証は /commit/{SHA}、差分は /compare/{Base}...{Tested} を使う。完全長のSHAで git merge-base --is-ancestor BASE TESTED、git log BASE..TESTED、git diff --name-status BASE...TESTED を確認する。別件があれば対象を切り分け、コミット一覧を添える。
- 所有者、公開範囲、対象枝の先端、対象コミット存在、Reportまでの差分を確認し、GitHubから再取得した各ファイルをGit blobと照合する。Markdownリンク、JSON構文・スキーマ、機密情報の非混入を再検査する。Tested以降の実装変更は再検証する。

## 送信前後の照合

送信許可、アカウント、プロジェクト、実際の会話URL・会話ID、指示原文と作業IDを照合する。疎通試験の登録先を流用しない。宛先不明・別会話・入力中なら送らない。報告IDとReport SHAで既送信を確認し、担当を一人に限定する。送信直前に再照合し、一度だけ投稿する。送信済み発言にIDと固定リンクが残ったことを読み戻す。成否不明なら再送せず履歴を確認する。会話の識別情報は非公開で扱う。

通常は500〜1,000字程度。重大障害、消失懸念、予算超過、セキュリティ問題、秘密混入、GitHub失敗、作業停止、独立未承認、重要なHuman判断では必要な詳細を加える。原因、影響、完了範囲、必要な対応を本文で説明し、未反映URLや秘密値を記さない。
