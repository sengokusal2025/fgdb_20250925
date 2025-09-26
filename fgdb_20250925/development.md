# FGDB システム改良用要件定義・仕様書 (Development Specification)

## 1. 改良概要

### 1.1 改良の目的
既存のFGDBシステムの可視化機能を強化し、よりインタラクティブで使いやすいグラフ表示システムを実現する。

### 1.2 主要改良項目
- 可視化ライブラリの変更（matplotlib → pyvis）
- インタラクティブ機能の追加
- 表示モードの拡張
- ユーザビリティの向上

### 1.3 改良対象ファイル
- show_fgdb.py（全面的な書き換え）
- lib.py（可視化関連機能の更新）
- 新規ファイル: visualization.py（可視化専用モジュール）

## 2. 技術仕様変更

### 2.1 ライブラリ変更

#### 2.1.1 削除ライブラリ
```python
# 削除
import matplotlib.pyplot as plt
```

#### 2.1.2 追加ライブラリ
```python
# 追加
from pyvis.network import Network
import pyperclip  # クリップボード操作用
import webbrowser  # ブラウザ自動起動用
```

### 2.2 依存関係
```text
pyvis==0.3.2
pyperclip==1.8.2
networkx==3.1  # 既存
```

## 3. 可視化機能詳細仕様

### 3.1 ノード形状定義

#### 3.1.1 形状マッピング
| ノードタイプ | 形状 | pyvisパラメータ |
|-------------|------|-----------------|
| ROOT (MG_ROOT, OG_ROOT) | ひし形 | shape='diamond' |
| Function Block (FB) | 矩形 | shape='box' |
| Data Block (DB) | 楕円 | shape='ellipse' |

#### 3.1.2 ノード属性設定
```python
def create_node_options(node_type, node_data):
    """
    ノードタイプに応じた表示オプションを生成
    
    Args:
        node_type: 'root', 'function', 'data'
        node_data: ノードのメタデータ（system.json相当）
    
    Returns:
        dict: pyvis用のノードオプション
    """
    base_options = {
        'label': node_data.get('head', node_data.get('code', '')[:8]),
        'title': f"Code: {node_data.get('code', '')}\n"
                f"Name: {node_data.get('name', '')}\n"
                f"Type: {node_data.get('category', '')}",
        'physics': True,
    }
    
    if node_type == 'root':
        base_options.update({
            'shape': 'diamond',
            'color': '#FF6B6B',
            'size': 25
        })
    elif node_type == 'function':
        base_options.update({
            'shape': 'box',
            'color': '#4ECDC4',
            'size': 20
        })
    elif node_type == 'data':
        base_options.update({
            'shape': 'ellipse',
            'color': '#45B7D1',
            'size': 20
        })
    
    return base_options
```

### 3.2 インタラクティブ機能

#### 3.2.1 ドラッグ機能
```python
# pyvisのデフォルト設定で有効化
network_options = {
    'physics': {
        'enabled': True,
        'stabilization': {
            'enabled': True,
            'iterations': 100
        }
    },
    'interaction': {
        'dragNodes': True,  # ノードのドラッグを有効化
        'dragView': True,   # ビューのドラッグを有効化
        'zoomView': True    # ズーム機能を有効化
    }
}
```

#### 3.2.2 クリックイベント処理
```python
def add_click_event(network):
    """
    ノードクリック時にコードをクリップボードにコピーする機能を追加
    
    Args:
        network: pyvis.Network オブジェクト
    """
    click_event = """
    network.on("click", function(params) {
        if (params.nodes.length > 0) {
            var nodeId = params.nodes[0];
            var node = nodes.get(nodeId);
            if (node && node.code) {
                // コードをクリップボードにコピー
                navigator.clipboard.writeText(node.code).then(
                    function() {
                        // 成功時の通知
                        alert('Copied to clipboard: ' + node.code.substring(0, 8) + '...');
                    },
                    function(err) {
                        // エラー時の通知
                        alert('Failed to copy: ' + err);
                    }
                );
            }
        }
    });
    """
    return click_event
```

### 3.3 表示モード仕様

#### 3.3.1 表示モード定義
| モード | 説明 | デフォルト |
|--------|------|------------|
| BOTH | Management GraphとOperation Graphを並列表示 | ✓ |
| MG_ONLY | Management Graphのみ表示 | - |
| OG_ONLY | Operation Graphのみ表示 | - |

#### 3.3.2 レイアウト仕様

##### 並列表示（BOTH モード）
```python
def create_dual_view_layout():
    """
    2つのグラフを並列表示するHTMLレイアウトを生成
    
    Returns:
        str: HTMLテンプレート
    """
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>FGDB Visualization</title>
        <style>
            body {
                margin: 0;
                padding: 0;
                font-family: Arial, sans-serif;
            }
            .container {
                display: flex;
                height: 100vh;
            }
            .graph-panel {
                flex: 1;
                position: relative;
                border: 1px solid #ddd;
            }
            .graph-title {
                position: absolute;
                top: 10px;
                left: 10px;
                background: rgba(255, 255, 255, 0.9);
                padding: 5px 10px;
                border-radius: 5px;
                z-index: 1000;
            }
            .control-panel {
                position: fixed;
                top: 10px;
                right: 10px;
                background: rgba(255, 255, 255, 0.95);
                padding: 10px;
                border-radius: 5px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
                z-index: 2000;
            }
            .control-button {
                margin: 5px;
                padding: 8px 16px;
                background: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 14px;
            }
            .control-button:hover {
                background: #45a049;
            }
            .control-button.active {
                background: #2196F3;
            }
        </style>
    </head>
    <body>
        <div class="control-panel">
            <button class="control-button active" onclick="showBoth()">Both Graphs</button>
            <button class="control-button" onclick="showMG()">MG Only</button>
            <button class="control-button" onclick="showOG()">OG Only</button>
        </div>
        <div class="container" id="container">
            <div class="graph-panel" id="mg-panel">
                <div class="graph-title">Management Graph</div>
                <div id="mg-graph" style="width: 100%; height: 100%;"></div>
            </div>
            <div class="graph-panel" id="og-panel">
                <div class="graph-title">Operation Graph</div>
                <div id="og-graph" style="width: 100%; height: 100%;"></div>
            </div>
        </div>
        <script>
            function showBoth() {
                document.getElementById('mg-panel').style.display = 'block';
                document.getElementById('og-panel').style.display = 'block';
                document.getElementById('mg-panel').style.flex = '1';
                document.getElementById('og-panel').style.flex = '1';
                updateButtonStates('both');
            }
            
            function showMG() {
                document.getElementById('mg-panel').style.display = 'block';
                document.getElementById('og-panel').style.display = 'none';
                document.getElementById('mg-panel').style.flex = '1';
                updateButtonStates('mg');
            }
            
            function showOG() {
                document.getElementById('mg-panel').style.display = 'none';
                document.getElementById('og-panel').style.display = 'block';
                document.getElementById('og-panel').style.flex = '1';
                updateButtonStates('og');
            }
            
            function updateButtonStates(active) {
                var buttons = document.querySelectorAll('.control-button');
                buttons.forEach(function(button) {
                    button.classList.remove('active');
                });
                if (active === 'both') buttons[0].classList.add('active');
                if (active === 'mg') buttons[1].classList.add('active');
                if (active === 'og') buttons[2].classList.add('active');
            }
        </script>
    </body>
    </html>
    """
    return html_template
```

## 4. 実装仕様

### 4.1 新規ファイル: visualization.py

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
FGDB Visualization Module
FGDBのグラフ構造を可視化するためのモジュール
"""

import os
import json
import pickle
from pyvis.network import Network
import webbrowser
import tempfile

class FGDBVisualizer:
    """FGDBの可視化を管理するクラス"""
    
    def __init__(self, fgdb_path='fgdb.pickle'):
        """
        初期化
        
        Args:
            fgdb_path: FGDBピクルファイルのパス
        """
        self.fgdb_path = fgdb_path
        self.mg = None  # Management Graph
        self.og = None  # Operation Graph
        self.load_graphs()
    
    def load_graphs(self):
        """グラフデータをロード"""
        with open(self.fgdb_path, 'rb') as f:
            data = pickle.load(f)
            self.mg = data['management_graph']
            self.og = data['operation_graph']
    
    def create_pyvis_network(self, graph, title="FGDB Graph"):
        """
        NetworkXグラフをpyvis Networkに変換
        
        Args:
            graph: NetworkXグラフオブジェクト
            title: グラフのタイトル
        
        Returns:
            Network: pyvisネットワークオブジェクト
        """
        net = Network(height='100%', width='100%', directed=True)
        
        # ノードの追加
        for node_id, node_data in graph.nodes(data=True):
            options = self._get_node_options(node_id, node_data)
            net.add_node(node_id, **options)
        
        # エッジの追加
        for source, target, edge_data in graph.edges(data=True):
            net.add_edge(source, target, **self._get_edge_options(edge_data))
        
        # ネットワーク設定
        self._configure_network(net)
        
        return net
    
    def _get_node_options(self, node_id, node_data):
        """ノードの表示オプションを取得"""
        # ノードタイプの判定
        if 'ROOT' in node_id:
            node_type = 'root'
        elif node_data.get('category') == 'function':
            node_type = 'function'
        else:
            node_type = 'data'
        
        # 表示ラベルの設定
        label = node_data.get('head', node_id[:8])
        
        # ツールチップの設定
        title = (f"Code: {node_data.get('code', node_id)}\n"
                f"Name: {node_data.get('name', '')}\n"
                f"Type: {node_data.get('category', node_type)}")
        
        # 形状と色の設定
        options = {
            'label': label,
            'title': title,
            'code': node_data.get('code', node_id),  # カスタム属性
        }
        
        if node_type == 'root':
            options.update({
                'shape': 'diamond',
                'color': '#FF6B6B',
                'size': 30
            })
        elif node_type == 'function':
            options.update({
                'shape': 'box',
                'color': '#4ECDC4',
                'size': 25
            })
        else:  # data
            options.update({
                'shape': 'ellipse',
                'color': '#45B7D1',
                'size': 25
            })
        
        return options
    
    def _get_edge_options(self, edge_data):
        """エッジの表示オプションを取得"""
        return {
            'color': '#999999',
            'arrows': 'to',
            'smooth': {
                'type': 'cubicBezier',
                'forceDirection': 'vertical'
            }
        }
    
    def _configure_network(self, net):
        """ネットワークの設定"""
        net.set_options("""
        {
            "physics": {
                "enabled": true,
                "barnesHut": {
                    "gravitationalConstant": -8000,
                    "centralGravity": 0.3,
                    "springLength": 150,
                    "springConstant": 0.04
                },
                "stabilization": {
                    "enabled": true,
                    "iterations": 200
                }
            },
            "interaction": {
                "dragNodes": true,
                "dragView": true,
                "zoomView": true,
                "hover": true,
                "tooltipDelay": 200
            },
            "nodes": {
                "font": {
                    "size": 14,
                    "face": "Arial"
                }
            },
            "edges": {
                "smooth": {
                    "type": "cubicBezier",
                    "roundness": 0.4
                },
                "arrows": {
                    "to": {
                        "enabled": true,
                        "scaleFactor": 0.5
                    }
                }
            }
        }
        """)
    
    def visualize(self, mode='both', output_file='fgdb_visualization.html'):
        """
        グラフを可視化
        
        Args:
            mode: 'both', 'mg', 'og' のいずれか
            output_file: 出力HTMLファイル名
        """
        if mode == 'both':
            self._visualize_both(output_file)
        elif mode == 'mg':
            self._visualize_single(self.mg, "Management Graph", output_file)
        elif mode == 'og':
            self._visualize_single(self.og, "Operation Graph", output_file)
        else:
            raise ValueError(f"Invalid mode: {mode}")
        
        # ブラウザで開く
        webbrowser.open(os.path.abspath(output_file))
    
    def _visualize_both(self, output_file):
        """2つのグラフを並列表示"""
        # HTMLテンプレートの作成
        html_content = self._create_dual_view_html()
        
        # Management Graphの生成
        mg_net = self.create_pyvis_network(self.mg, "Management Graph")
        mg_html = mg_net.generate_html()
        
        # Operation Graphの生成
        og_net = self.create_pyvis_network(self.og, "Operation Graph")
        og_html = og_net.generate_html()
        
        # HTMLの統合
        final_html = self._merge_html(html_content, mg_html, og_html)
        
        # ファイル出力
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_html)
    
    def _visualize_single(self, graph, title, output_file):
        """単一グラフの可視化"""
        net = self.create_pyvis_network(graph, title)
        net.show(output_file)
    
    def _create_dual_view_html(self):
        """並列表示用のHTMLテンプレートを生成"""
        # 3.3.2項のHTMLテンプレートを返す
        return """[HTMLテンプレート - 実装時に完全版を挿入]"""
    
    def _merge_html(self, template, mg_html, og_html):
        """複数のHTMLを統合"""
        # 実装詳細は省略（実際の実装時に記述）
        pass
```

### 4.2 改良版 show_fgdb.py

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
FGDB Visualization Script
FGDBのグラフ構造をインタラクティブに可視化
"""

import argparse
from visualization import FGDBVisualizer

def main():
    """メイン関数"""
    # コマンドライン引数の解析
    parser = argparse.ArgumentParser(description='Visualize FGDB graphs')
    parser.add_argument(
        '--mode',
        choices=['both', 'mg', 'og'],
        default='both',
        help='Visualization mode (default: both)'
    )
    parser.add_argument(
        '--output',
        default='fgdb_visualization.html',
        help='Output HTML file name'
    )
    parser.add_argument(
        '--pickle',
        default='fgdb.pickle',
        help='FGDB pickle file path'
    )
    
    args = parser.parse_args()
    
    # 可視化の実行
    visualizer = FGDBVisualizer(args.pickle)
    visualizer.visualize(mode=args.mode, output_file=args.output)
    
    print(f"Visualization created: {args.output}")
    print("The graph has been opened in your default browser.")
    print("\nInteractive features:")
    print("- Drag nodes to reposition")
    print("- Click nodes to copy their code to clipboard")
    print("- Use buttons to switch between views (in 'both' mode)")

if __name__ == '__main__':
    main()
```

## 5. インストール手順

### 5.1 必要パッケージのインストール

```bash
# requirements.txt の更新
networkx==3.1
pyvis==0.3.2
pyperclip==1.8.2

# インストールコマンド
pip install -r requirements.txt
```

### 5.2 ブラウザ要件
- モダンブラウザ（Chrome, Firefox, Edge等）
- JavaScript有効
- Clipboard API対応

## 6. 使用方法

### 6.1 コマンドライン使用例

```bash
# デフォルト（両グラフ並列表示）
python show_fgdb.py

# Management Graphのみ
python show_fgdb.py --mode mg

# Operation Graphのみ
python show_fgdb.py --mode og

# 出力ファイル指定
python show_fgdb.py --output my_graph.html
```

### 6.2 インタラクティブ操作

| 操作 | 説明 |
|------|------|
| ノードドラッグ | マウスでノードをドラッグして位置を変更 |
| ノードクリック | クリックしてコードをクリップボードにコピー |
| ビュー切り替え | ボタンクリックで表示モードを変更 |
| ズーム | マウスホイールでズームイン/アウト |
| パン | 背景をドラッグしてビューを移動 |

## 7. テスト計画

### 7.1 機能テスト

| テスト項目 | 期待結果 | 優先度 |
|-----------|---------|--------|
| ノード形状表示 | ROOT:ひし形、FB:矩形、DB:楕円 | 高 |
| ドラッグ操作 | ノードが滑らかに移動 | 高 |
| クリック→コピー | コードがクリップボードにコピーされる | 高 |
| 表示モード切替 | ボタンで3モードが切り替わる | 高 |
| ツールチップ表示 | ホバーで詳細情報表示 | 中 |

### 7.2 互換性テスト

- ブラウザ: Chrome, Firefox, Edge, Safari
- OS: Windows, macOS, Linux
- 画面サイズ: 1920x1080, 1366x768, モバイル表示

## 8. 移行計画

### 8.1 既存システムとの互換性
- fgdb.pickleファイルフォーマットは変更なし
- 既存のlib.pyの基本機能は維持
- add_block.py, operation.pyへの影響なし

### 8.2 段階的移行

1. **Phase 1**: visualization.pyの実装とテスト
2. **Phase 2**: show_fgdb.pyの置き換え
3. **Phase 3**: 旧可視化コードの削除
4. **Phase 4**: ドキュメント更新

## 9. 性能要件

### 9.1 パフォーマンス目標
- ノード数1000個まで：レスポンス時間 < 2秒
- ノード数100個まで：スムーズなドラッグ操作（60fps）

### 9.2 最適化方針
- 大規模グラフ時の段階的レンダリング
- ノードのクラスタリング機能（将来実装）

## 10. エラー処理

### 10.1 エラーケース

| エラー | 対処 |
|--------|------|
| pickle読み込み失敗 | エラーメッセージ表示、デフォルトグラフ生成 |
| ブラウザ起動失敗 | ファイルパスを表示、手動で開くよう案内 |
| クリップボードアクセス失敗 | アラートでコード表示、手動コピー促す |

### 10.2 エラーメッセージ例

```javascript
// クリップボードエラー時
alert('Failed to copy to clipboard.\nCode: ' + node.code + '\nPlease copy manually.');
```

## 11. セキュリティ考慮事項

### 11.1 クリップボードアクセス
- HTTPS環境またはlocalhost環境でのみ動作
- ユーザーの明示的なクリック操作が必要

### 11.2 HTMLインジェクション対策
- ノードラベル、ツールチップのエスケープ処理
- 外部スクリプトの読み込み禁止

## 12. 今後の拡張案

### 12.1 追加機能候補
- ノードの検索機能
- グラフのエクスポート（PNG, SVG）
- リアルタイム更新
- 実行履歴のアニメーション表示

### 12.2 UI/UX改善
- ダークモード対応
- カスタムテーマ設定
- ショートカットキー対応

## 改訂履歴

| 版数 | 日付 | 内容 | 作成者 |
|-----|------|------|--------|
| 1.0 | 2025-01-25 | 初版作成 | - |

---

本仕様書は、FGDBシステムの可視化機能改良における要件と実装仕様を定義したものである。実装にあたっては、段階的な移行とテストを重視し、既存システムとの互換性を保ちながら改良を進めること。