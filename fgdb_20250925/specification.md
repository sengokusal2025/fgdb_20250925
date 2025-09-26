# Functional Graph DataBase (FGDB) システム要件定義・仕様書

## 1. システム概要

### 1.1 システム名称
Functional Graph DataBase (FGDB)

### 1.2 システムの目的
関数の実行履歴を管理し、入出力の依存関係を追跡可能なグラフデータベースシステムを提供する。

### 1.3 設計思想
- "y=f(x)"なる関数が与えられた場合、xを引数（入力:独立変数）にとるfの実行(operation)によりy（出力：従属変数）が生じると解釈
- operation毎に新しいy（y+timestamp）が生成される
- 関数の実行履歴と構成要素を2つのグラフで管理

## 2. システム構成

### 2.1 グラフ構造

#### 2.1.1 Functional Graph (FG)
複数のgraphからなるgraph groupの総称

#### 2.1.2 Management Graph (MG)
- **目的**: 構成要素の管理
- **構造**: nodeは登録順に繋ぐ
- **特徴**: 新規登録nodeの親は直前に登録したnode

#### 2.1.3 Operation Graph (OG)
- **目的**: 実行履歴の管理
- **構造**: 
  - 独立変数の親はroot
  - 実行する関数の独立変数を親node、従属変数を子node、関数をedgeとする構造

### 2.2 グラフ要素

#### 2.2.1 Function Block (FB)
- **定義**: 関数の呼称
- **MGでの役割**: node
- **OGでの役割**: edge
- **実体構成**:
  - フォルダ名: {function block folder}
  - 格納ファイル: func.py, func.txt

#### 2.2.2 Data Block (DB)
- **定義**: （独立、従属）変数の呼称
- **MG, OGでの役割**: node
- **実体構成**:
  - フォルダ名: {data block folder}
  - 格納ファイル: data.csv

## 3. ファイル構成

### 3.1 システムファイル

| ファイル名 | 用途 |
|-----------|------|
| init.py | rootの作成スクリプト |
| lib.py | 各種関数を管理するライブラリ |
| fgdb.pickle | グラフデータの永続化ファイル |
| add_block.py | ブロック登録スクリプト |
| operation.py | 関数実行管理スクリプト |
| show_fgdb.py | グラフ可視化スクリプト |
| system.json | ブロックメタデータ |

### 3.2 ブロック管理ファイル

#### 3.2.1 system.json の構造
```json
{
  "category": "function" | "data",
  "name": "{block folder basename}",
  "id": "{name} + timestamp",
  "code": "hash(id)",
  "path": "{full path of code folder}",
  "head": "{first 8 characters of code}"
}
```

## 4. 機能仕様

### 4.1 初期化機能 (init.py)

#### 4.1.1 機能概要
構成グラフのrootノードを作成し、FGDBを初期化

#### 4.1.2 処理内容
1. Management GraphのROOTノード作成
2. Operation GraphのROOTノード作成
3. fgdb.pickleファイルの初期生成

### 4.2 ブロック登録機能 (add_block.py)

#### 4.2.1 機能概要
関数ブロック・データブロックをFGDBに登録

#### 4.2.2 コマンドインターフェース
```bash
# 関数ブロック登録
python add_block.py -f {function block folder}

# データブロック登録
python add_block.py -d {data block folder}
```

#### 4.2.3 処理フロー
1. current directory (fgdbのfolder)に{block folder}をコピー
2. フォルダ名をhash(folder名 + timestamp)に変更
3. system.jsonファイルを作成・保存
4. 変更した名前を使ってnodeを作成、FGに登録

#### 4.2.4 オプション仕様
- **-f**: Function Block の登録（MGにFBを登録）
- **-d**: Data Block の登録（MG, OGにDBを登録）

### 4.3 関数実行機能 (operation.py)

#### 4.3.1 機能概要
関数実行の管理とバッチファイル自動生成

#### 4.3.2 入力形式
operation.txt ファイルに以下の2形式をサポート：

1. **名前形式**: `y=f(x)`
2. **ハッシュコード形式**: `y=<64文字のハッシュコード>(<64文字のハッシュコード>)`

#### 4.3.3 処理フロー
1. operation.txtファイルの解析
2. system.jsonの作成（従属変数用）
3. バッチファイル（operation.bat）の自動生成
4. バッチファイルの実行
5. 実行時に作成される出力フォルダにsystem.json保存
6. FGに従属変数を登録（MGとOGの両方）

#### 4.3.4 バッチファイル生成仕様
```bash
python ./{function_code}/func.py -i {input_code} -o {output_code}
```

### 4.4 可視化機能 (show_fgdb.py)

#### 4.4.1 機能概要
FGDBのグラフ構造を可視化

#### 4.4.2 表示仕様
- **ROOTノード**: ひし形
- **Function Block (MG)**: 矩形
- **Data Block**: 楕円

#### 4.4.3 処理内容
1. fgdb.pickleをロード
2. matplotlibを使用してグラフを可視化
3. MGとOGを別々のサブプロットで表示

## 5. 実行手順

### 5.1 基本ワークフロー
```bash
# 1. 初期化
python init.py

# 2. 関数・変数登録
python add_block.py -f {function block folder}
python add_block.py -d {data block folder}

# 3. 入力ファイル(operation.txt)からバッチファイル自動生成
#    + 実際の関数実行（生成されたバッチファイルの実行）
#    + 作成された出力をFGDBに登録(実行履歴記録)
python operation.py -i operation.txt

# 4. FGDBの可視化
python show_fgdb.py
```

## 6. 実装要件

### 6.1 開発言語
- Python 3.x

### 6.2 使用ライブラリ
- NetworkX: グラフ構造の管理
- Matplotlib: グラフの可視化
- その他標準ライブラリ: os, json, hashlib, pickle, argparse, subprocess, shutil, datetime, re

### 6.3 コーディング規約
- コードは英語で記述
- 解説・コメントは日本語で記述

### 6.4 出力先
- ./fgdb ディレクトリに全ファイルを保存

## 7. データ構造仕様

### 7.1 グラフノード属性

#### 7.1.1 Function Blockノード
```python
{
    "category": "function",
    "name": str,
    "id": str,
    "code": str,
    "path": str,
    "head": str
}
```

#### 7.1.2 Data Blockノード
```python
{
    "category": "data",
    "name": str,
    "id": str,
    "code": str,
    "path": str,
    "head": str
}
```

### 7.2 エッジ属性

#### 7.2.1 Operation Graphエッジ
```python
{
    "function_code": str,
    "function_name": str,
    "timestamp": str
}
```

## 8. エラー処理

### 8.1 入力検証
- ファイル存在確認
- フォルダ構造の妥当性確認
- operation.txt形式の検証

### 8.2 実行時エラー
- バッチファイル実行エラーの捕捉
- グラフ操作エラーの処理

## 9. 拡張機能仕様

### 9.1 ハッシュコード形式サポート
- 64文字のハッシュコードを認識する正規表現パターン
- use_codesフラグによる処理方式の自動切り替え
- 名前形式との完全な後方互換性

### 9.2 登録順管理
- Management Graphでの登録順序の保持
- last_registered_node属性による親子関係の管理

## 10. テスト要件

### 10.1 単体テスト
- 各スクリプトの個別動作確認
- エラー処理の妥当性確認

### 10.2 結合テスト
- 完全ワークフローの動作確認
- 名前形式・ハッシュコード形式の両対応確認

### 10.3 期待される動作
- 初期化後: MG/OGにROOTノードのみ存在
- ブロック登録後: MGに登録順でノードが追加
- 関数実行後: OGに実行履歴、MGに出力ノードが追加
- 可視化: 両グラフが正しい形状で表示

## 11. 制約事項

### 11.1 ファイルエンコーディング
- UTF-8を標準とする
- Windows環境でのcp932エンコーディング問題に注意

### 11.2 フォルダ命名規則
- ハッシュコードによる一意性の保証
- タイムスタンプによる時系列管理

## 12. 今後の拡張予定

### 12.1 機能拡張
- 複数入力関数のサポート
- 条件分岐を含む実行フローの管理
- Webインターフェースの追加

### 12.2 性能改善
- 大規模グラフの最適化
- 並列実行のサポート

## 改訂履歴

| 版数 | 日付 | 内容 | 作成者 |
|-----|------|------|--------|
| 1.0 | 2025-01-25 | 初版作成 | - |
| 1.1 | 2025-01-25 | ハッシュコード形式サポート追加 | - |

---

本仕様書は、Functional Graph DataBase (FGDB) システムの実装における要件と仕様を定義したものである。実装にあたっては、本仕様書に準拠し、必要に応じて詳細設計を行うこと。