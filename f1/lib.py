"""
Utility library for f1 function block.
Provides common functions for CSV data processing and function application.

Constants SLOPE and INTERCEPT define the linear transform:
    y = SLOPE * x + INTERCEPT
Modifying them updates behavior consistently across the codebase.
"""

import csv
import os
import sys
import logging
from typing import List, Union

# Transformation parameters (spec: y = -5*x + 1)
SLOPE: int = -5
INTERCEPT: int = 1


def load_csv(filepath: str) -> List[float]:
    """
    Load numerical data from CSV file

    Args:
        filepath: Path to input CSV file

    Returns:
        List of numerical values

    Raises:
        FileNotFoundError: If input file doesn't exist
        ValueError: If data cannot be converted to numbers
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Input file not found: {filepath}")

    data = []
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for line_num, row in enumerate(reader, start=2):
                try:
                    value = float(row['data'])
                    data.append(value)
                except ValueError:
                    logging.warning(f"Invalid data at line {line_num}, skipping")
                except KeyError:
                    raise ValueError(f"Invalid CSV format: 'data' column not found")
    except Exception as e:
        if isinstance(e, (FileNotFoundError, ValueError)):
            raise
        raise ValueError(f"Error reading CSV file: {e}")

    return data


def save_csv(data: List[float], filepath: str) -> None:
    """
    Save numerical data to CSV file

    Args:
        data: List of numerical values to save
        filepath: Path to output CSV file

    Raises:
        PermissionError: If cannot write to output location
        OSError: If insufficient disk space
    """
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(filepath)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
        except OSError as e:
            raise OSError(f"Cannot create output directory: {e}")

    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['data'])  # Header
            for value in data:
                writer.writerow([value])
    except PermissionError:
        raise PermissionError(f"Permission denied: {filepath}")
    except OSError as e:
        if "No space left on device" in str(e) or "Insufficient" in str(e):
            raise OSError("Insufficient disk space")
        raise


def apply_function(x: Union[int, float, List[Union[int, float]]]) -> Union[int, float, List[Union[int, float]]]:
    """
    Apply the transformation function y = SLOPE*x + INTERCEPT

    Args:
        x: Input value(s) - single number or list of numbers

    Returns:
        Transformed value(s) with same type as input
    """
    if isinstance(x, list):
        return [SLOPE * value + INTERCEPT for value in x]
    else:
        return SLOPE * x + INTERCEPT


def display_data(data: List[float]) -> None:
    """
    Display data to standard output for debugging

    Args:
        data: List of numerical values to display
    """
    print("Data contents:")
    for i, value in enumerate(data):
        print(f"  [{i}]: {value}")
    print(f"Total items: {len(data)}")


def write_abstract_function(output_folder: str) -> None:
    """
    Write abstract function representation to func.txt

    Args:
        output_folder: Directory where func.txt will be created

    Raises:
        PermissionError: If cannot write to output location
    """
    # Create output directory if it doesn't exist
    if not os.path.exists(output_folder):
        try:
            os.makedirs(output_folder)
        except OSError as e:
            raise OSError(f"Cannot create output directory: {e}")

    func_path = os.path.join(output_folder, 'func.txt')
    try:
        with open(func_path, 'w', encoding='utf-8') as file:
            file.write('y=f1(x)\n')
    except PermissionError:
        raise PermissionError(f"Permission denied: {func_path}")
