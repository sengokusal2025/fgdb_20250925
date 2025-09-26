"""Test code for f1 function block."""

import os
import tempfile
import unittest
from unittest.mock import patch

from lib import load_data, save_data, apply_function, print_data, save_abstract_function
from func import process_data, parse_arguments


class TestLibFunctions(unittest.TestCase):
    """Test cases for lib.py functions."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_csv = os.path.join(self.test_dir, 'test.csv')
        self.test_func = os.path.join(self.test_dir, 'func.txt')

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_load_data_normal(self):
        """Test normal data loading."""
        # Create test CSV file
        with open(self.test_csv, 'w', encoding='utf-8') as f:
            f.write('data\n1\n3\n56\n23\n664\n')

        result = load_data(self.test_csv)
        expected = [1.0, 3.0, 56.0, 23.0, 664.0]
        self.assertEqual(result, expected)

    def test_load_data_file_not_found(self):
        """Test file not found error."""
        with self.assertRaises(FileNotFoundError):
            load_data('nonexistent.csv')

    def test_load_data_empty_file(self):
        """Test empty file handling."""
        with open(self.test_csv, 'w', encoding='utf-8') as f:
            f.write('')

        with self.assertRaises(ValueError):
            load_data(self.test_csv)

    def test_load_data_invalid_data(self):
        """Test invalid numeric data."""
        with open(self.test_csv, 'w', encoding='utf-8') as f:
            f.write('data\n1\ninvalid\n3\n')

        with self.assertRaises(ValueError):
            load_data(self.test_csv)

    def test_save_data(self):
        """Test data saving functionality."""
        test_data = [1.0, 2.0, 3.0]
        save_data(test_data, self.test_csv)

        # Verify saved data
        with open(self.test_csv, 'r', encoding='utf-8') as f:
            content = f.read()

        expected = 'data\n1.0\n2.0\n3.0\n'
        self.assertEqual(content, expected)

    def test_apply_function(self):
        """Test transformation function accuracy."""
        # Test cases: y = -5*x + 1
        test_cases = [
            (0, 1.0),
            (1, -4.0),
            (-1, 6.0),
            (10, -49.0),
            (0.5, -1.5)
        ]

        for input_val, expected in test_cases:
            result = apply_function(input_val)
            self.assertAlmostEqual(result, expected, places=10)

    def test_print_data(self):
        """Test data printing functionality."""
        # Create test file
        with open(self.test_csv, 'w', encoding='utf-8') as f:
            f.write('data\n1\n2\n3\n')

        with patch('builtins.print') as mock_print:
            print_data(self.test_csv)
            mock_print.assert_called_once_with('data\n1\n2\n3')

    def test_print_data_file_not_found(self):
        """Test print_data with nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            print_data('nonexistent.csv')

    def test_save_abstract_function(self):
        """Test abstract function saving."""
        save_abstract_function(self.test_func)

        with open(self.test_func, 'r', encoding='utf-8') as f:
            content = f.read()

        self.assertEqual(content, 'y=f1(x)')


class TestFuncFunctions(unittest.TestCase):
    """Test cases for func.py functions."""

    def setUp(self):
        """Set up test fixtures."""
        self.input_dir = tempfile.mkdtemp()
        self.output_dir = tempfile.mkdtemp()
        self.input_csv = os.path.join(self.input_dir, 'data.csv')

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.input_dir, ignore_errors=True)
        shutil.rmtree(self.output_dir, ignore_errors=True)

    def test_process_data_integration(self):
        """Test end-to-end data processing."""
        # Create input data
        with open(self.input_csv, 'w', encoding='utf-8') as f:
            f.write('data\n1\n3\n56\n23\n664\n')

        # Process data
        process_data(self.input_dir, self.output_dir)

        # Verify output data
        output_csv = os.path.join(self.output_dir, 'data.csv')
        self.assertTrue(os.path.exists(output_csv))

        result_data = load_data(output_csv)
        expected_data = [-4.0, -14.0, -279.0, -114.0, -3319.0]  # y = -5*x + 1

        self.assertEqual(len(result_data), len(expected_data))
        for result, expected in zip(result_data, expected_data):
            self.assertAlmostEqual(result, expected, places=10)

        # Verify function file
        func_file = os.path.join(self.output_dir, 'func.txt')
        self.assertTrue(os.path.exists(func_file))

        with open(func_file, 'r', encoding='utf-8') as f:
            func_content = f.read()
        self.assertEqual(func_content, 'y=f1(x)')

    def test_process_data_input_not_found(self):
        """Test processing with missing input file."""
        with self.assertRaises(FileNotFoundError):
            process_data(self.input_dir, self.output_dir)

    @patch('sys.argv', ['func.py', '-i', 'input_folder', '-o', 'output_folder'])
    def test_parse_arguments(self):
        """Test argument parsing."""
        args = parse_arguments()
        self.assertEqual(args.input, 'input_folder')
        self.assertEqual(args.output, 'output_folder')


class TestBoundaryValues(unittest.TestCase):
    """Test cases for boundary values and edge cases."""

    def test_large_numbers(self):
        """Test processing with large numbers."""
        large_num = 1e6
        result = apply_function(large_num)
        expected = -5.0 * large_num + 1.0
        self.assertAlmostEqual(result, expected)

    def test_negative_numbers(self):
        """Test processing with negative numbers."""
        negative_num = -100.0
        result = apply_function(negative_num)
        expected = -5.0 * negative_num + 1.0  # 501.0
        self.assertAlmostEqual(result, expected)

    def test_zero_value(self):
        """Test processing with zero."""
        result = apply_function(0.0)
        expected = 1.0
        self.assertEqual(result, expected)

    def test_decimal_precision(self):
        """Test processing with high precision decimals."""
        precision_num = 1.23456789
        result = apply_function(precision_num)
        expected = -5.0 * precision_num + 1.0
        self.assertAlmostEqual(result, expected, places=10)


def run_performance_test():
    """Performance test for large data sets."""
    import time

    # Create large dataset (10,000 elements)
    large_data = list(range(10000))

    start_time = time.time()
    processed_data = [apply_function(x) for x in large_data]
    end_time = time.time()

    processing_time = end_time - start_time
    print(f"Performance test: Processed {len(large_data)} elements in {processing_time:.4f} seconds")

    # Performance requirement: 10,000 elements in under 5 seconds
    assert processing_time < 5.0, f"Performance requirement failed: {processing_time:.4f}s > 5.0s"
    print("Performance test: PASSED")


if __name__ == '__main__':
    print("Running unit tests...")

    # Run unit tests
    unittest.main(verbosity=2, exit=False)

    print("\n" + "="*50)
    print("Running performance test...")

    # Run performance test
    try:
        run_performance_test()
    except AssertionError as e:
        print(f"Performance test: FAILED - {e}")
    except Exception as e:
        print(f"Performance test: ERROR - {e}")

    print("\nAll tests completed.")