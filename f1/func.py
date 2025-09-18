#!/usr/bin/env python3
"""
Main execution module for f1 function block
Applies linear transformation y = -5*x + 1 to CSV data
"""

import argparse
import os
import sys
from typing import Optional

from lib import (
    load_csv,
    save_csv,
    apply_function,
    display_data,
    write_abstract_function,
    SLOPE,
    INTERCEPT,
)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command line arguments

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='f1 Function Block: Apply linear transformation y = -5*x + 1 to CSV data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -i input_data -o output_data
  %(prog)s --input ./data --output ./results
        """
    )

    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input folder path containing data.csv'
    )

    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output folder path for results'
    )

    return parser.parse_args()


def process_data(input_folder: str, output_folder: str) -> int:
    """
    Process data through the complete pipeline

    Args:
        input_folder: Path to input folder containing data.csv
        output_folder: Path to output folder for results

    Returns:
        Exit code (0=success, >0=error)
    """
    # Construct file paths
    input_path = os.path.join(input_folder, 'data.csv')
    output_path = os.path.join(output_folder, 'data.csv')

    try:
        # Load data
        print(f"Processing data from {input_path}...")
        data = load_csv(input_path)

        if not data:
            print("Warning: No data found in input file")
            return 0

        # Apply transformation function
        print(f"Applied function: y = {SLOPE}*x + {INTERCEPT}")
        transformed_data = apply_function(data)

        # Save results
        save_csv(transformed_data, output_path)
        print(f"Results saved to {output_path}")

        # Write abstract function
        write_abstract_function(output_folder)
        print(f"Abstract function saved to {os.path.join(output_folder, 'func.txt')}")

        # Display data for verification
        print("\nInput data:")
        display_data(data)
        print("\nOutput data:")
        display_data(transformed_data)

        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"Data processing error: {e}", file=sys.stderr)
        return 3
    except PermissionError as e:
        print(f"Permission error: {e}", file=sys.stderr)
        return 4
    except OSError as e:
        print(f"File system error: {e}", file=sys.stderr)
        return 4
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 3


def main() -> int:
    """
    Main entry point

    Returns:
        Exit code
    """
    try:
        args = parse_arguments()
    except SystemExit as e:
        return e.code if e.code is not None else 1

    # Validate input arguments
    if not os.path.exists(args.input):
        print(f"Error: Input folder does not exist: {args.input}", file=sys.stderr)
        return 1

    if not os.path.isdir(args.input):
        print(f"Error: Input path is not a directory: {args.input}", file=sys.stderr)
        return 1

    # Process the data
    return process_data(args.input, args.output)


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
