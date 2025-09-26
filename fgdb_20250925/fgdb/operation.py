#!/usr/bin/env python3
"""
FGDB Operation Execution Script

This script manages function execution by parsing operation.txt file,
generating batch files, and registering execution results in the FGDB system.

Supports two input formats:
1. Name format: y=f(x)
2. Hash code format: <64-char-hash>=<64-char-hash>(<64-char-hash>)

Usage:
    python operation.py -i operation.txt
"""

import argparse
import os
import sys
import subprocess
from lib import FGDBManager


def read_operation_file(file_path):
    """
    Read and parse operation file

    Args:
        file_path (str): Path to operation file

    Returns:
        list: List of operation strings
    """
    operations = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if line and not line.startswith("#"):  # Skip empty lines and comments
                operations.append((line_num, line))
    return operations


def execute_batch_file(batch_path):
    """
    Execute generated batch file

    Args:
        batch_path (str): Path to batch file

    Returns:
        tuple: (return_code, stdout, stderr)
    """
    try:
        # Execute batch file
        result = subprocess.run(
            batch_path,
            shell=True,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Execution timeout (5 minutes exceeded)"
    except Exception as e:
        return -1, "", str(e)


def process_operations(input_file, manager):
    """
    Process all operations from input file

    Args:
        input_file (str): Path to operation input file
        manager (FGDBManager): FGDB manager instance

    Returns:
        dict: Processing results
    """
    operations = read_operation_file(input_file)
    results = {
        "total_operations": len(operations),
        "successful": 0,
        "failed": 0,
        "details": []
    }

    print(f"Processing {len(operations)} operations from {input_file}")
    print("-" * 60)

    for line_num, operation_text in operations:
        print(f"\nOperation {line_num}: {operation_text}")

        try:
            # Parse operation
            operation_info = manager.parse_operation(operation_text)
            print(f"- Parsed: {operation_info['output']} = {operation_info['function']}({operation_info['input']})")

            # Execute operation
            execution_result = manager.execute_operation(operation_info)
            print(f"- Batch file created: {execution_result['batch_file']}")
            print(f"- Command: {execution_result['command']}")

            # Execute batch file
            return_code, stdout, stderr = execute_batch_file(execution_result["batch_file"])

            if return_code == 0:
                print(f"- Execution: SUCCESS")
                if stdout:
                    print(f"- Output: {stdout.strip()}")

                # Save FGDB with new nodes/edges
                manager.save_fgdb()
                results["successful"] += 1

                result_detail = {
                    "line": line_num,
                    "operation": operation_text,
                    "status": "success",
                    "output_folder": execution_result["output_folder"],
                    "output_node": execution_result["output_node"]
                }
            else:
                print(f"- Execution: FAILED (return code: {return_code})")
                if stderr:
                    print(f"- Error: {stderr.strip()}")
                results["failed"] += 1

                result_detail = {
                    "line": line_num,
                    "operation": operation_text,
                    "status": "failed",
                    "error": stderr.strip() if stderr else f"Return code: {return_code}"
                }

            results["details"].append(result_detail)

        except Exception as e:
            print(f"- Error: {e}")
            results["failed"] += 1
            results["details"].append({
                "line": line_num,
                "operation": operation_text,
                "status": "error",
                "error": str(e)
            })

    return results


def main():
    """Main function for operation execution"""
    parser = argparse.ArgumentParser(
        description="Execute operations from file and register results in FGDB",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Operation file format:
  # Comments start with #
  y=f(x)                                           # Name format
  <hash>=<hash>(<hash>)                           # Hash code format

Examples:
  python operation.py -i operation.txt
        """
    )

    parser.add_argument(
        "-i", "--input",
        metavar="FILE",
        required=True,
        help="Input file containing operations to execute"
    )

    args = parser.parse_args()

    try:
        # Check input file exists
        if not os.path.exists(args.input):
            print(f"Error: Input file not found: {args.input}")
            sys.exit(1)

        # Initialize FGDB manager
        manager = FGDBManager()

        # Process operations
        results = process_operations(args.input, manager)

        # Print summary
        print("\n" + "=" * 60)
        print("EXECUTION SUMMARY")
        print("=" * 60)
        print(f"Total operations: {results['total_operations']}")
        print(f"Successful: {results['successful']}")
        print(f"Failed: {results['failed']}")

        if results["failed"] > 0:
            print("\nFailed operations:")
            for detail in results["details"]:
                if detail["status"] in ["failed", "error"]:
                    print(f"- Line {detail['line']}: {detail['operation']}")
                    print(f"  Error: {detail.get('error', 'Unknown error')}")

        # Exit with appropriate code
        sys.exit(0 if results["failed"] == 0 else 1)

    except FileNotFoundError as e:
        print(f"Error: FGDB not initialized. Please run 'python init.py' first.")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()