# Music DL

Windows で YouTube 動画1本の音声を MP3 に保存します。保存する権利または許諾がある動画だけにご利用ください。

1. デスクトップの **Music DL** をダブルクリックします。
2. 動画の URL をコピーし、**貼り付け** を押します。
3. **MP3をダウンロード** を押します。保存先と音質は **設定** から変更でき、次回も引き継がれます。

保存が完了したら、左下の **Downloads を開く**（保存先の名前）から MP3 を確認できます。同名の曲は「曲名 (2).mp3」のように別名で保存します。

## ショートカットがない場合

Python 3.14（py ランチャー付き）と PATH 上の FFmpeg が必要です。プロジェクトフォルダで次のコマンドを実行します。

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

ショートカットも同じ [run.ps1](run.ps1) を呼び出し、必要に応じて仮想環境と依存パッケージを準備します。[導入とトラブル対応](.docs/05_UIOperationDesign.md#d-98bbb2166f) · [文書一覧](.docs/00_DocumentIndex.md)
