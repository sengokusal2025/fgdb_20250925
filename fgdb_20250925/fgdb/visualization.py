#!/usr/bin/env python3
"""
FGDB Visualization Module

This module provides interactive visualization capabilities for FGDB graph structures
using pyvis for web-based interactive displays.
"""

import os
import json
import pickle
import tempfile
import webbrowser
from pyvis.network import Network


class FGDBVisualizer:
    """Class for managing FGDB visualization with interactive web interface"""

    def __init__(self, fgdb_path='fgdb.pickle'):
        """
        Initialize FGDB Visualizer

        Args:
            fgdb_path (str): Path to FGDB pickle file
        """
        self.fgdb_path = fgdb_path
        self.mg = None  # Management Graph
        self.og = None  # Operation Graph
        self.load_graphs()

    def load_graphs(self):
        """Load graph data from pickle file"""
        if not os.path.exists(self.fgdb_path):
            raise FileNotFoundError(f"FGDB pickle file not found: {self.fgdb_path}")

        try:
            with open(self.fgdb_path, 'rb') as f:
                data = pickle.load(f)
                self.mg = data['management_graph']
                self.og = data['operation_graph']
        except Exception as e:
            raise RuntimeError(f"Failed to load FGDB data: {e}")

    def create_pyvis_network(self, graph, title="FGDB Graph"):
        """
        Convert NetworkX graph to pyvis Network

        Args:
            graph: NetworkX graph object
            title (str): Graph title

        Returns:
            Network: pyvis network object
        """
        net = Network(height='100%', width='100%', directed=True, bgcolor='#ffffff')

        # Add nodes
        for node_id, node_data in graph.nodes(data=True):
            options = self._get_node_options(node_id, node_data)
            net.add_node(node_id, **options)

        # Add edges
        for source, target, edge_data in graph.edges(data=True):
            edge_options = self._get_edge_options(edge_data)
            net.add_edge(source, target, **edge_options)

        # Configure network settings
        self._configure_network(net)

        return net

    def _get_node_options(self, node_id, node_data):
        """
        Get node display options based on node type

        Args:
            node_id (str): Node ID
            node_data (dict): Node attributes

        Returns:
            dict: Node display options
        """
        # Determine node type
        if 'ROOT' in node_id:
            node_type = 'root'
        elif node_data.get('category') == 'function':
            node_type = 'function'
        else:
            node_type = 'data'

        # Set display label
        label = node_data.get('head', node_id[:8])

        # Set tooltip
        code = node_data.get('code', node_id)
        title = (f"Code: {code}\n"
                f"Name: {node_data.get('name', '')}\n"
                f"Type: {node_data.get('category', node_type)}")

        # Base options
        options = {
            'label': label,
            'title': title,
            'code': code,  # Custom attribute for click events
            'font': {'size': 14, 'face': 'Arial'},
            'borderWidth': 2,
            'shadow': {'enabled': True, 'size': 10, 'x': 3, 'y': 3, 'color': 'rgba(0,0,0,0.3)'}
        }

        # Set shape and color based on node type
        if node_type == 'root':
            options.update({
                'shape': 'diamond',
                'color': {
                    'background': '#FF6B6B',
                    'border': '#E74C3C',
                    'highlight': {'background': '#FF8E8E', 'border': '#C0392B'}
                },
                'size': 30
            })
        elif node_type == 'function':
            options.update({
                'shape': 'box',
                'color': {
                    'background': '#4ECDC4',
                    'border': '#26A69A',
                    'highlight': {'background': '#80CBC4', 'border': '#00695C'}
                },
                'size': 25
            })
        else:  # data
            options.update({
                'shape': 'ellipse',
                'color': {
                    'background': '#45B7D1',
                    'border': '#2196F3',
                    'highlight': {'background': '#81C784', 'border': '#1976D2'}
                },
                'size': 25
            })

        return options

    def _get_edge_options(self, edge_data):
        """
        Get edge display options

        Args:
            edge_data (dict): Edge attributes

        Returns:
            dict: Edge display options
        """
        options = {
            'color': {'color': '#999999', 'highlight': '#333333'},
            'arrows': {'to': {'enabled': True, 'scaleFactor': 1}},
            'smooth': {'type': 'cubicBezier', 'forceDirection': 'vertical', 'roundness': 0.4},
            'width': 2,
            'selectionWidth': 3
        }

        # Add function code and head for Operation Graph edges
        func_code = edge_data.get('function_code', '')
        func_name = edge_data.get('function_name', '')

        if func_code:
            # Use head (first 8 characters) as label
            func_head = func_code[:8] if len(func_code) >= 8 else func_code
            options['label'] = func_head
            options['font'] = {'size': 12, 'align': 'middle'}
            options['code'] = func_code  # Store full code for click event
        elif func_name:
            # Fallback to function name if no code available
            options['label'] = func_name
            options['font'] = {'size': 12, 'align': 'middle'}

        return options

    def _configure_network(self, net):
        """
        Configure network physics and interaction settings

        Args:
            net (Network): pyvis network object
        """
        # Use minimal configuration to avoid API issues
        try:
            net.barnes_hut()
        except:
            pass

    def _get_click_event_script(self):
        """
        Generate JavaScript for click event handling

        Returns:
            str: JavaScript code for click events
        """
        return """
        <script type="text/javascript">
        // Add click event after network is initialized
        network.on("click", function(params) {
            if (params.nodes.length > 0) {
                var nodeId = params.nodes[0];
                var nodeData = nodes.get(nodeId);
                if (nodeData && nodeData.code) {
                    // Try to copy to clipboard
                    if (navigator.clipboard) {
                        navigator.clipboard.writeText(nodeData.code).then(
                            function() {
                                alert('Code copied to clipboard:\\n' +
                                      nodeData.code.substring(0, 16) + '...');
                            },
                            function(err) {
                                alert('Failed to copy to clipboard.\\n' +
                                      'Code: ' + nodeData.code + '\\n' +
                                      'Please copy manually.');
                            }
                        );
                    } else {
                        // Fallback for browsers without clipboard API
                        alert('Clipboard API not available.\\n' +
                              'Code: ' + nodeData.code + '\\n' +
                              'Please copy manually.');
                    }
                }
            }
        });
        </script>
        """

    def visualize(self, mode='both', output_file='fgdb_visualization.html', auto_open=True):
        """
        Visualize graphs with specified mode

        Args:
            mode (str): 'both', 'mg', or 'og'
            output_file (str): Output HTML file name
            auto_open (bool): Whether to open in browser automatically
        """
        if mode == 'both':
            self._visualize_both(output_file)
        elif mode == 'mg':
            self._visualize_single(self.mg, "Management Graph", output_file)
        elif mode == 'og':
            self._visualize_single(self.og, "Operation Graph", output_file)
        else:
            raise ValueError(f"Invalid mode: {mode}. Use 'both', 'mg', or 'og'.")

        # Open in browser
        if auto_open:
            file_path = os.path.abspath(output_file)
            try:
                webbrowser.open(f'file://{file_path}')
            except Exception as e:
                print(f"Failed to open browser: {e}")
                print(f"Please manually open: {file_path}")

    def _visualize_both(self, output_file):
        """
        Create dual-frame visualization with separate MG and OG frames

        Args:
            output_file (str): Output HTML file name
        """
        # Create separate networks for MG and OG
        mg_net = self.create_pyvis_network(self.mg, "Management Graph")
        og_net = self.create_pyvis_network(self.og, "Operation Graph")

        # Configure networks
        self._configure_network(mg_net)
        self._configure_network(og_net)

        # Generate HTML components
        mg_html = mg_net.generate_html()
        og_html = og_net.generate_html()

        # Extract JavaScript and data from generated HTML
        mg_script = self._extract_graph_script(mg_html, "mg")
        og_script = self._extract_graph_script(og_html, "og")

        # Create dual-frame HTML
        dual_html = self._create_dual_frame_html(mg_script, og_script)

        # Write to file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(dual_html)

    def _visualize_single(self, graph, title, output_file):
        """
        Create single graph visualization

        Args:
            graph: NetworkX graph object
            title (str): Graph title
            output_file (str): Output HTML file name
        """
        net = self.create_pyvis_network(graph, title)

        # Generate HTML and add click events
        try:
            net.show(output_file)
        except AttributeError:
            # Fallback for older pyvis versions
            net.save_graph(output_file)

        # Read the generated file and add click event script
        with open(output_file, 'r', encoding='utf-8') as f:
            html_content = f.read()

        # Insert click event script before closing body tag
        click_script = self._get_click_event_script()
        html_content = html_content.replace('</body>', click_script + '\n</body>')

        # Write back to file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

    def _extract_graph_script(self, html_content, prefix):
        """
        Extract JavaScript code and data from generated HTML

        Args:
            html_content (str): Generated HTML content
            prefix (str): Prefix for variable names

        Returns:
            dict: Extracted script components
        """
        import re

        # Extract nodes data
        nodes_match = re.search(r'nodes = new vis\.DataSet\((.*?)\);', html_content, re.DOTALL)
        nodes_data = nodes_match.group(1) if nodes_match else '[]'

        # Extract edges data
        edges_match = re.search(r'edges = new vis\.DataSet\((.*?)\);', html_content, re.DOTALL)
        edges_data = edges_match.group(1) if edges_match else '[]'

        # Extract options
        options_match = re.search(r'var options = ({.*?});', html_content, re.DOTALL)
        options_data = options_match.group(1) if options_match else '{}'

        return {
            'nodes': nodes_data,
            'edges': edges_data,
            'options': options_data,
            'prefix': prefix
        }

    def _create_dual_frame_html(self, mg_script, og_script):
        """
        Create HTML with dual frames for MG and OG

        Args:
            mg_script (dict): Management Graph script data
            og_script (dict): Operation Graph script data

        Returns:
            str: Complete HTML content
        """
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>FGDB Dual-Frame Interactive Visualization</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.2/dist/vis-network.min.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.2/dist/dist/vis-network.min.css">
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            height: 100vh;
            overflow: hidden;
        }}
        .header {{
            background: rgba(255, 255, 255, 0.95);
            padding: 10px 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 2000;
            position: relative;
            height: 60px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .header h1 {{
            margin: 0;
            color: #2c3e50;
            font-size: 22px;
        }}
        .container {{
            display: flex;
            height: calc(100vh - 80px);
            gap: 10px;
            padding: 10px;
        }}
        .graph-frame {{
            flex: 1;
            background: white;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            overflow: hidden;
            position: relative;
        }}
        .graph-title {{
            position: absolute;
            top: 15px;
            left: 15px;
            background: rgba(255, 255, 255, 0.95);
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
            color: #34495e;
            z-index: 1000;
            box-shadow: 0 2px 10px rgba(0,0,0,0.15);
            font-size: 14px;
        }}
        .mg-title {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }}
        .og-title {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
        }}
        #mg-network, #og-network {{
            width: 100%;
            height: 100%;
            border: none;
        }}
        .control-panel {{
            display: flex;
            gap: 10px;
        }}
        .control-button {{
            padding: 8px 16px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 20px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }}
        .control-button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        }}
        .control-button.active {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }}
        .instructions {{
            position: absolute;
            bottom: 15px;
            left: 15px;
            background: rgba(255, 255, 255, 0.95);
            padding: 10px 15px;
            border-radius: 8px;
            font-size: 11px;
            color: #7f8c8d;
            z-index: 1000;
            box-shadow: 0 2px 10px rgba(0,0,0,0.15);
            max-width: 250px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>FGDB Interactive Dual-Frame Visualization</h1>
        <div class="control-panel">
            <button class="control-button active" onclick="showBoth()">Both Graphs</button>
            <button class="control-button" onclick="showMG()">Management Only</button>
            <button class="control-button" onclick="showOG()">Operation Only</button>
            <button class="control-button" onclick="resetViews()">Reset Layout</button>
        </div>
    </div>

    <div class="container" id="container">
        <div class="graph-frame" id="mg-frame">
            <div class="graph-title mg-title">Management Graph (MG)</div>
            <div id="mg-network"></div>
        </div>
        <div class="graph-frame" id="og-frame">
            <div class="graph-title og-title">Operation Graph (OG)</div>
            <div id="og-network"></div>
        </div>
    </div>

    <div class="instructions">
        <strong>Interactive Features:</strong><br>
        • Drag nodes to reposition<br>
        • Click nodes to copy node code<br>
        • Click edges to copy function code<br>
        • Mouse wheel to zoom<br>
        • Drag background to pan
    </div>

    <script type="text/javascript">
        // Global variables
        var mgNetwork, ogNetwork;
        var mgNodes, mgEdges, ogNodes, ogEdges;

        function initializeGraphs() {{
            // Management Graph
            mgNodes = new vis.DataSet({mg_script['nodes']});
            mgEdges = new vis.DataSet({mg_script['edges']});
            var mgData = {{nodes: mgNodes, edges: mgEdges}};
            var mgOptions = {mg_script['options']};

            var mgContainer = document.getElementById('mg-network');
            mgNetwork = new vis.Network(mgContainer, mgData, mgOptions);

            // Operation Graph
            ogNodes = new vis.DataSet({og_script['nodes']});
            ogEdges = new vis.DataSet({og_script['edges']});
            var ogData = {{nodes: ogNodes, edges: ogEdges}};
            var ogOptions = {og_script['options']};

            var ogContainer = document.getElementById('og-network');
            ogNetwork = new vis.Network(ogContainer, ogData, ogOptions);

            // Add click events
            addClickEvents();
        }}

        function addClickEvents() {{
            // MG click events
            mgNetwork.on("click", function(params) {{
                handleClick(params, mgNodes, mgEdges, "MG");
            }});

            // OG click events
            ogNetwork.on("click", function(params) {{
                handleClick(params, ogNodes, ogEdges, "OG");
            }});
        }}

        function handleClick(params, nodes, edges, graphType) {{
            // Handle node clicks
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                var nodeData = nodes.get(nodeId);
                if (nodeData && nodeData.code) {{
                    copyToClipboard(nodeData.code, 'Node', nodeData.label || nodeId);
                }}
            }}
            // Handle edge clicks
            else if (params.edges.length > 0) {{
                var edgeId = params.edges[0];
                var edgeData = edges.get(edgeId);
                if (edgeData && edgeData.code) {{
                    copyToClipboard(edgeData.code, 'Function Edge', edgeData.label || edgeId);
                }}
            }}
        }}

        function copyToClipboard(code, itemType, label) {{
            if (navigator.clipboard) {{
                navigator.clipboard.writeText(code).then(
                    function() {{
                        alert(itemType + ' code copied to clipboard:\\n' +
                              'Label: ' + label + '\\n' +
                              'Code: ' + code.substring(0, 16) + '...');
                    }},
                    function(err) {{
                        alert('Failed to copy to clipboard.\\n' +
                              'Type: ' + itemType + '\\n' +
                              'Label: ' + label + '\\n' +
                              'Code: ' + code + '\\n' +
                              'Please copy manually.');
                    }}
                );
            }} else {{
                alert('Clipboard API not available.\\n' +
                      'Type: ' + itemType + '\\n' +
                      'Label: ' + label + '\\n' +
                      'Code: ' + code + '\\n' +
                      'Please copy manually.');
            }}
        }}

        // View control functions
        function showBoth() {{
            document.getElementById('mg-frame').style.display = 'block';
            document.getElementById('og-frame').style.display = 'block';
            document.getElementById('mg-frame').style.flex = '1';
            document.getElementById('og-frame').style.flex = '1';
            updateButtonStates('both');
            setTimeout(function() {{
                mgNetwork.fit();
                ogNetwork.fit();
            }}, 100);
        }}

        function showMG() {{
            document.getElementById('mg-frame').style.display = 'block';
            document.getElementById('og-frame').style.display = 'none';
            document.getElementById('mg-frame').style.flex = '1';
            updateButtonStates('mg');
            setTimeout(function() {{
                mgNetwork.fit();
            }}, 100);
        }}

        function showOG() {{
            document.getElementById('mg-frame').style.display = 'none';
            document.getElementById('og-frame').style.display = 'block';
            document.getElementById('og-frame').style.flex = '1';
            updateButtonStates('og');
            setTimeout(function() {{
                ogNetwork.fit();
            }}, 100);
        }}

        function resetViews() {{
            mgNetwork.fit();
            ogNetwork.fit();
        }}

        function updateButtonStates(active) {{
            var buttons = document.querySelectorAll('.control-button');
            buttons.forEach(function(button) {{
                button.classList.remove('active');
            }});

            if (active === 'both') buttons[0].classList.add('active');
            if (active === 'mg') buttons[1].classList.add('active');
            if (active === 'og') buttons[2].classList.add('active');
        }}

        // Initialize on page load
        window.onload = function() {{
            initializeGraphs();
        }};
    </script>
</body>
</html>"""

    def _create_dual_view_html(self):
        """
        Create HTML template for dual-view visualization

        Returns:
            str: HTML template with placeholders
        """
        return """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>FGDB Interactive Visualization</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }
        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 15px 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 2000;
            position: relative;
        }
        .header h1 {
            margin: 0;
            color: #2c3e50;
            font-size: 24px;
            display: inline-block;
        }
        .container {
            display: flex;
            height: calc(100vh - 70px);
        }
        .graph-panel {
            flex: 1;
            position: relative;
            background: white;
            margin: 10px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .graph-title {
            position: absolute;
            top: 15px;
            left: 15px;
            background: rgba(255, 255, 255, 0.95);
            padding: 8px 15px;
            border-radius: 20px;
            font-weight: 600;
            color: #34495e;
            z-index: 1000;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }
        .control-panel {
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 15px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 2000;
        }
        .control-button {
            margin: 3px;
            padding: 10px 18px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }
        .control-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        }
        .control-button.active {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .instructions {
            position: absolute;
            bottom: 20px;
            left: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 12px 18px;
            border-radius: 8px;
            font-size: 12px;
            color: #7f8c8d;
            z-index: 1000;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            max-width: 300px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>FGDB Interactive Graph Visualization</h1>
    </div>
    <div class="control-panel">
        <button class="control-button active" onclick="showBoth()">Both Graphs</button>
        <button class="control-button" onclick="showMG()">Management Graph</button>
        <button class="control-button" onclick="showOG()">Operation Graph</button>
    </div>
    <div class="container" id="container">
        <div class="graph-panel" id="mg-panel">
            <div class="graph-title">Management Graph (MG)</div>
            <div id="mg-graph" style="width: 100%; height: 100%;">{{MG_CONTENT}}</div>
        </div>
        <div class="graph-panel" id="og-panel">
            <div class="graph-title">Operation Graph (OG)</div>
            <div id="og-graph" style="width: 100%; height: 100%;">{{OG_CONTENT}}</div>
        </div>
    </div>
    <div class="instructions">
        <strong>Interactive Features:</strong><br>
        • Drag nodes to reposition<br>
        • Click nodes to copy code to clipboard<br>
        • Mouse wheel to zoom<br>
        • Drag background to pan view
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
</html>"""

    def get_graph_statistics(self):
        """
        Get statistics about the graphs

        Returns:
            dict: Graph statistics
        """
        mg_stats = {
            'nodes': len(self.mg.nodes),
            'edges': len(self.mg.edges),
            'categories': {}
        }

        og_stats = {
            'nodes': len(self.og.nodes),
            'edges': len(self.og.edges),
            'categories': {}
        }

        # Count by category for MG
        for node_id, attrs in self.mg.nodes(data=True):
            category = attrs.get('category', 'unknown')
            mg_stats['categories'][category] = mg_stats['categories'].get(category, 0) + 1

        # Count by category for OG
        for node_id, attrs in self.og.nodes(data=True):
            category = attrs.get('category', 'unknown')
            og_stats['categories'][category] = og_stats['categories'].get(category, 0) + 1

        return {
            'management_graph': mg_stats,
            'operation_graph': og_stats
        }

    def print_statistics(self):
        """Print graph statistics to console"""
        stats = self.get_graph_statistics()

        print("FGDB Graph Statistics")
        print("=" * 40)

        print(f"Management Graph:")
        print(f"  - Nodes: {stats['management_graph']['nodes']}")
        print(f"  - Edges: {stats['management_graph']['edges']}")
        for category, count in stats['management_graph']['categories'].items():
            print(f"  - {category}: {count}")

        print(f"\nOperation Graph:")
        print(f"  - Nodes: {stats['operation_graph']['nodes']}")
        print(f"  - Edges: {stats['operation_graph']['edges']}")
        for category, count in stats['operation_graph']['categories'].items():
            print(f"  - {category}: {count}")