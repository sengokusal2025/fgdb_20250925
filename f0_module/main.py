"""Simple test runner for the f0 Function Block.

Runs a small end-to-end check:
- Generate default-count random numbers
- Save to CSV in a temporary output folder under f0/_out
- Load them back and print to stdout
"""

import os
import shutil

from . import lib


def main() -> None:
    here = os.path.dirname(__file__)
    out_dir = os.path.join(here, "_out")
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    numbers = lib.generate_random_numbers()
    csv_path = lib.save_numbers_csv(numbers, out_dir)
    lib.write_func_signature()

    loaded = lib.load_numbers_csv(csv_path)
    lib.print_numbers(loaded)


if __name__ == "__main__":
    main()

