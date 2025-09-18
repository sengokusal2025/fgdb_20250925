# f0-MCP-Server

このフォルダは、Function Block `f0` を Model Context Protocol (MCP) サーバとして提供する実装です。Python の MCP SDK を用いて、`tools` と `resources` を公開します。

## 提供インターフェース

- tools
  - `generate_randoms(n: int = 5, output_folder?: str)`
    - 乱数を `n` 個生成し、`output_folder`（省略時は `f0_mcp/data`）に `data.csv` を保存。
    - 返り値: 成功メッセージ（保存先絶対パス含む）
  - `read_data(path?: str)`
    - `data.csv` を読み込み、リスト化したデータを返す（省略時は `f0_mcp/data/data.csv`）。
  - `print_data(path?: str)`
    - 上記と同じデータを返す（クライアント側で出力用途に利用可能）。
  - `get_abstract_expression()`
    - 文字列 "y=f0()" を返す。

- resources
  - `data://data.csv`
    - `f0_mcp/data/data.csv` の内容（text/csv）を返す。

## 実行方法（stdio）

```bash
python -m f0_mcp.server_mcp
```

MCP Inspector などのクライアントで stdio トランスポートに接続して tools/resources を呼び出してください。

## 依存関係

- Python 3.10+
- MCP SDK: `modelcontextprotocol`

ローカル開発用:

```bash
pip install -r f0_mcp/requirements.txt
```

## メモ（バリデーション/制限）

- `n` は 0 以上の整数のみ受け付けます。
- 既定の保存先は `f0_mcp/data`。任意パス指定時は同ディレクトリが作成されます。
- リソース `data://data.csv` は上記既定パスを参照します。

