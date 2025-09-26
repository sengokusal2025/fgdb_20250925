#!/usr/bin/env python3
"""
FGDB Block Registration Script

This script registers function blocks and data blocks into the FGDB system.
Function blocks are registered in Management Graph, while data blocks are
registered in both Management Graph and Operation Graph.

Usage:
    python add_block.py -f {function_block_folder}
    python add_block.py -d {data_block_folder}
"""

import argparse
import os
import sys
from lib import FGDBManager, validate_block_structure


def register_function_block(folder_path, manager):
    """
    Register function block to FGDB

    Args:
        folder_path (str): Path to function block folder
        manager (FGDBManager): FGDB manager instance

    Returns:
        str: Registered node ID
    """
    # Validate folder structure
    if not validate_block_structure(folder_path, "function"):
        raise ValueError(f"Invalid function block structure: {folder_path}")

    # Register function block
    node_id = manager.add_function_block(folder_path)
    manager.save_fgdb()

    print(f"Function block registered successfully!")
    print(f"- Source folder: {folder_path}")
    print(f"- Node ID: {node_id}")
    print(f"- Hash code: {node_id}")

    return node_id


def register_data_block(folder_path, manager):
    """
    Register data block to FGDB

    Args:
        folder_path (str): Path to data block folder
        manager (FGDBManager): FGDB manager instance

    Returns:
        str: Registered node ID
    """
    # Validate folder structure
    if not validate_block_structure(folder_path, "data"):
        raise ValueError(f"Invalid data block structure: {folder_path}")

    # Register data block
    node_id = manager.add_data_block(folder_path)
    manager.save_fgdb()

    print(f"Data block registered successfully!")
    print(f"- Source folder: {folder_path}")
    print(f"- Node ID: {node_id}")
    print(f"- Hash code: {node_id}")
    print(f"- Registered in: Management Graph + Operation Graph")

    return node_id


def main():
    """Main function for block registration"""
    parser = argparse.ArgumentParser(
        description="Register function or data blocks to FGDB",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Register function block
  python add_block.py -f ./my_function

  # Register data block
  python add_block.py -d ./my_data
        """
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "-f", "--function",
        metavar="FOLDER",
        help="Register function block from specified folder"
    )
    group.add_argument(
        "-d", "--data",
        metavar="FOLDER",
        help="Register data block from specified folder"
    )

    args = parser.parse_args()

    try:
        # Initialize FGDB manager
        manager = FGDBManager()

        if args.function:
            folder_path = os.path.abspath(args.function)
            if not os.path.exists(folder_path):
                print(f"Error: Folder not found: {folder_path}")
                sys.exit(1)

            register_function_block(folder_path, manager)

        elif args.data:
            folder_path = os.path.abspath(args.data)
            if not os.path.exists(folder_path):
                print(f"Error: Folder not found: {folder_path}")
                sys.exit(1)

            register_data_block(folder_path, manager)

    except FileNotFoundError as e:
        print(f"Error: FGDB not initialized. Please run 'python init.py' first.")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()