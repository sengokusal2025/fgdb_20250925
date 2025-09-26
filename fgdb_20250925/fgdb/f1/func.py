"""Main execution file for f1 function block processing."""

import argparse
import logging
import os
import sys
from typing import List

from lib import load_data, save_data, apply_function, save_abstract_function


def setup_logging() -> None:
    """Setup logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments.

    Returns:
        argparse.Namespace: Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='f1 Function Block: Apply transformation y = -5*x + 1 to input data'
    )
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input folder containing data.csv'
    )
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output folder for processed data'
    )

    return parser.parse_args()


def process_data(input_path: str, output_path: str) -> None:
    """Process data transformation.

    Args:
        input_path (str): Path to input folder
        output_path (str): Path to output folder

    Raises:
        FileNotFoundError: If input file does not exist
        ValueError: If data processing fails
    """
    input_file = os.path.join(input_path, 'data.csv')
    output_file = os.path.join(output_path, 'data.csv')
    func_file = os.path.join(output_path, 'func.txt')

    logger = logging.getLogger(__name__)

    try:
        # Load input data
        logger.info(f"Loading data from: {input_file}")
        input_data = load_data(input_file)
        logger.info(f"Loaded {len(input_data)} data points")

        # Apply transformation function
        logger.info("Applying transformation function: y = -5*x + 1")
        output_data = [apply_function(x) for x in input_data]

        # Save output data
        logger.info(f"Saving transformed data to: {output_file}")
        save_data(output_data, output_file)

        # Save abstract function
        logger.info(f"Saving function expression to: {func_file}")
        save_abstract_function(func_file)

        logger.info("Processing completed successfully")

    except FileNotFoundError as e:
        logger.error(f"File not found error: {e}")
        raise
    except ValueError as e:
        logger.error(f"Data processing error: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise


def main() -> None:
    """Main execution function."""
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        args = parse_arguments()

        logger.info("Starting f1 function block processing")
        logger.info(f"Input folder: {args.input}")
        logger.info(f"Output folder: {args.output}")

        # Validate input folder exists
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input folder does not exist: {args.input}")

        # Create output folder if it doesn't exist
        os.makedirs(args.output, exist_ok=True)

        # Process the data
        process_data(args.input, args.output)

    except Exception as e:
        logger.error(f"Processing failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()