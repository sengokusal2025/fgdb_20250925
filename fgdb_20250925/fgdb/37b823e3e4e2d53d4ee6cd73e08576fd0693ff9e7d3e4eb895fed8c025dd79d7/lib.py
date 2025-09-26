"""Utility functions for f1 function block processing."""

import csv
import os
from typing import List


def load_data(filepath: str) -> List[float]:
    """Load data from CSV file.

    Args:
        filepath (str): Path to input CSV file

    Returns:
        list: List of numeric values

    Raises:
        FileNotFoundError: If the input file does not exist
        ValueError: If data cannot be converted to float
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Input file not found: {filepath}")

    data = []
    with open(filepath, 'r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)

        # Skip header row
        header = next(reader, None)
        if header is None:
            raise ValueError("Empty CSV file")

        for row_num, row in enumerate(reader, start=2):
            if not row:
                continue
            try:
                value = float(row[0])
                data.append(value)
            except (ValueError, IndexError) as e:
                raise ValueError(f"Invalid numeric data at line {row_num}: {row}")

    return data


def save_data(data: List[float], filepath: str) -> None:
    """Save data to CSV file.

    Args:
        data (list): List of numeric values
        filepath (str): Path to output CSV file
    """
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        # Write header
        writer.writerow(['data'])

        # Write data
        for value in data:
            writer.writerow([value])


def apply_function(x: float) -> float:
    """Apply transformation function.

    Args:
        x (float): Input value

    Returns:
        float: Transformed value (y = -5*x + 1)
    """
    return -5.0 * x + 1.0


def print_data(filepath: str) -> None:
    """Print data content to stdout.

    Args:
        filepath (str): Path to CSV file

    Raises:
        FileNotFoundError: If the file does not exist
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as file:
        print(file.read().strip())


def save_abstract_function(filepath: str) -> None:
    """Save abstract function expression.

    Args:
        filepath (str): Path to output func.txt
    """
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as file:
        file.write('y=f1(x)')