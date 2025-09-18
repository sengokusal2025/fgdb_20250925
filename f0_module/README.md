# f0 Function Block

本 Function Block は、指定個数の乱数を生成し、CSV 形式の縦持ちデータとして保存します。また、保存データの読み込みと標準出力への表示、抽象関数表現 `func.txt` の出力を行います。

## フォルダ構成

```
f0/
 ├─ data.csv           # 出力データ（実行時に生成）
 ├─ func.py            # 実行用スクリプト (CLI)
 ├─ lib.py             # 乱数生成・保存・読み込み・表示など
 ├─ main.py            # テスト用メインスクリプト
 ├─ README.md          # このファイル
 ├─ requirements.txt   # 依存ライブラリ定義
 ├─ func.txt           # 抽象関数表現出力ファイル（実行時に生成）
 └─ specification.md   # 仕様書（リポジトリ直下のもの）
```

## 実行方法

- デフォルト実行（乱数 5 個）:

```
python -m f0.func -o out
```

- 生成数を指定:

```
python -m f0.func -o out -n 10
```

- テスト実行（生成→保存→読み込み→表示）:

```
python -m f0.main
```

## 入出力

- 入力引数
  - `-o, --output`: 出力フォルダ（必須）
  - `-n, --num`: 生成する乱数の数（省略時 5）

- 出力ファイル
  - `{output}/data.csv`
  - `f0/func.txt`

## 仕様に関するメモ

- 乱数の範囲は `0..1000`（両端含む）
- CSV はヘッダ `data` を先頭行に持つ縦持ち形式
- 実装は Python 標準ライブラリのみを使用
