#!/usr/bin/env python3
"""
FGDB Interactive Visualization Script

This script provides interactive web-based visualization of FGDB graph structures
using pyvis for enhanced user experience with drag-and-drop, click events,
and multiple viewing modes.

Usage:
    python show_fgdb.py [--mode {both,mg,og}] [--output OUTPUT] [--pickle PICKLE]
"""

import argparse
import os
import sys
from visualization import FGDBVisualizer


def main():
    """Main function for interactive graph visualization"""
    parser = argparse.ArgumentParser(
        description='Interactive FGDB Graph Visualization',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Visualization modes:
  both    - Display Management Graph and Operation Graph side by side (default)
  mg      - Display Management Graph only
  og      - Display Operation Graph only

Interactive features:
  - Drag nodes to reposition them
  - Click nodes to copy their code to clipboard
  - Use control buttons to switch between viewing modes
  - Mouse wheel to zoom in/out
  - Drag background to pan the view

Examples:
  python show_fgdb.py                     # Default: both graphs
  python show_fgdb.py --mode mg           # Management Graph only
  python show_fgdb.py --mode og           # Operation Graph only
  python show_fgdb.py --output my_viz.html # Custom output file
        """
    )

    parser.add_argument(
        '--mode',
        choices=['both', 'mg', 'og'],
        default='both',
        help='Visualization mode (default: both)'
    )
    parser.add_argument(
        '--output',
        default='fgdb_visualization.html',
        help='Output HTML file name (default: fgdb_visualization.html)'
    )
    parser.add_argument(
        '--pickle',
        default='fgdb.pickle',
        help='FGDB pickle file path (default: fgdb.pickle)'
    )
    parser.add_argument(
        '--no-browser',
        action='store_true',
        help='Do not automatically open browser'
    )

    args = parser.parse_args()

    try:
        # Create visualizer
        visualizer = FGDBVisualizer(args.pickle)

        # Display statistics
        visualizer.print_statistics()

        # Check if graphs have data
        stats = visualizer.get_graph_statistics()
        total_nodes = stats['management_graph']['nodes'] + stats['operation_graph']['nodes']

        if total_nodes == 0:
            print("\nNo data to visualize. Please initialize FGDB and add some blocks first.")
            print("Run: python init.py")
            return

        print(f"\nGenerating interactive visualization...")
        print(f"Mode: {args.mode}")
        print(f"Output: {args.output}")

        # Generate visualization
        visualizer.visualize(
            mode=args.mode,
            output_file=args.output,
            auto_open=not args.no_browser
        )

        print(f"\nVisualization created successfully: {args.output}")
        if not args.no_browser:
            print("The visualization has been opened in your default browser.")
        else:
            print(f"Please manually open: {os.path.abspath(args.output)}")

        print("\nInteractive features:")
        print("- Drag nodes to reposition them")
        print("- Click nodes to copy their code to clipboard")
        print("- Use control buttons to switch between views (in 'both' mode)")
        print("- Mouse wheel to zoom, drag background to pan")

    except FileNotFoundError as e:
        print(f"Error: FGDB not initialized. Please run 'python init.py' first.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()