# SSW製品検索 ビルド用スクリプト

このフォルダには、アプリ（リポジトリ直下の index.html など）を作り直すための作業ファイルが入っています。
カタログPDFと価格表Excelは公開しないため、このリポジトリには入れていません。作り直すときは手元に置いてください。

## 必要なもの（リポジトリには入っていない）

- `tools/ssw/src.pdf` … SSホワイト 切削研磨バー カタログ（2027年1月5日価格）
- `tools/work/ssw_price.xlsx` … SSW価格表（2027-01-05）

## ファイル

- `work/data.json` … カタログから読み取った全181品目の元データ（品番・価格・寸法・ISOなど）
- `work/page.html` … 画面のひな形。`__DATA__` に製品データが入る
- `work/build.py` … data.json・価格表・カタログPDFから `site/ssw-search.html` を作る。品名の変更、許容回転数、作業部長の修正、画像の差し替えなどもここで行う
- `work/pwa.py` … `site/` からホーム画面アプリ一式（index.html・sw.js・manifest・アイコン）をリポジトリ直下に書き出す
- `work/offline.py` … 画像を埋め込んだ1ファイルのオフライン版HTMLを作る
- `work/parse.py`・`imgs.py`・`specs.py`・`iso.py` … 最初にカタログPDFからデータと画像を取り出したときの補助スクリプト

## 作り直す手順（tools フォルダで実行）

```bash
cp -r ../img work/img
mkdir -p site && cp -r ../cat site/cat
python3 work/build.py "$PWD"
python3 work/pwa.py "$PWD/site" ..
python3 work/offline.py "$PWD/site" "SSW製品検索_オフライン版.html"
```

修正したら `work/page.html` の「表示版：」の日付も更新する。

必要なPythonライブラリ: pymupdf, openpyxl, pillow
