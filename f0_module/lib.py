import csv
import os
import random
from typing import List


DEFAULT_COUNT = 5
RANDOM_MIN = 0
RANDOM_MAX = 1000


def generate_random_numbers(count: int = DEFAULT_COUNT) -> List[int]:
    """Generate a list of pseudo-random integers.

    Args:
        count: Number of integers to generate.

    Returns:
        List of generated integers.
    """
    if count < 0:
        raise ValueError("count must be non-negative")
    return [random.randint(RANDOM_MIN, RANDOM_MAX) for _ in range(count)]


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def save_numbers_csv(numbers: List[int], output_folder: str) -> str:
    """Save numbers to CSV in vertical format with header 'data'.

    Args:
        numbers: List of integers to save.
        output_folder: Destination directory.

    Returns:
        Path to the written CSV file.
    """
    ensure_dir(output_folder)
    csv_path = os.path.join(output_folder, "data.csv")
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["data"])
        for n in numbers:
            writer.writerow([n])
    return csv_path


def load_numbers_csv(csv_path: str) -> List[int]:
    """Load numbers from a CSV with a single 'data' column."""
    numbers: List[int] = []
    with open(csv_path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header or header[0] != "data":
            raise ValueError("Invalid CSV format: expected header 'data'")
        for row in reader:
            if not row:
                continue
            numbers.append(int(row[0]))
    return numbers


def print_numbers(numbers: List[int]) -> None:
    """Print numbers to stdout, one per line."""
    for n in numbers:
        print(n)


def write_func_signature() -> str:
    """Write abstract function representation to f0/func.txt.

    Returns:
        Path to the written func.txt file.
    """
    here = os.path.dirname(__file__)
    path = os.path.join(here, "func.txt")
    with open(path, mode="w", encoding="utf-8") as f:
        f.write("y=f0()\n")
    return path

