# Music DL

Windows で YouTube 動画1本の音声を MP3 に保存します。保存する権利または許諾がある動画だけにご利用ください。

1. デスクトップの **Music DL** をダブルクリックします。
2. 動画の URL をコピーし、**貼り付け** を押します。
3. 保存先と音質を確認し、**MP3をダウンロード** を押します。次回も同じ設定を使えます。

**DONE** が出たら、画面の「保存先」に表示されたフォルダで MP3 を開いてください。

## ショートカットがない場合

Python 3.14（py ランチャー付き）と PATH 上の FFmpeg が必要です。プロジェクトフォルダで次のコマンドを実行します。

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

ショートカットも同じ [run.ps1](run.ps1) を呼び出し、必要に応じて仮想環境と依存パッケージを準備します。[導入とトラブル対応](.docs/05_UIOperationDesign.md#d-98bbb2166f) · [文書一覧](.docs/00_DocumentIndex.md)
