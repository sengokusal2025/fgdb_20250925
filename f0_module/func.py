import argparse
import os

from . import lib


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate random numbers and save to CSV.")
    parser.add_argument("-o", "--output", required=True, help="Output folder for data.csv")
    parser.add_argument("-n", "--num", type=int, default=lib.DEFAULT_COUNT, help="Number of random numbers to generate (default: 5)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    count = args.num
    out_dir = args.output

    numbers = lib.generate_random_numbers(count)
    csv_path = lib.save_numbers_csv(numbers, out_dir)

    # Also write abstract function representation
    func_path = lib.write_func_signature()

    # Optional: demonstrate load and print for convenience
    loaded = lib.load_numbers_csv(csv_path)
    lib.print_numbers(loaded)

    # Print hints for callers (to stderr would be nicer, but keep simple)
    print(f"\nSaved CSV: {os.path.abspath(csv_path)}")
    print(f"Wrote func.txt: {os.path.abspath(func_path)}")


if __name__ == "__main__":
    main()

