#!/usr/bin/env python3
"""
Test module for f1 function block
Unit tests for all major functions and error conditions
"""

import unittest
import tempfile
import os
import csv
import shutil
from io import StringIO
import sys

from lib import load_csv, save_csv, apply_function, display_data, write_abstract_function


class TestF1Functions(unittest.TestCase):
    """Test cases for f1 function block utilities"""

    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.test_csv_path = os.path.join(self.test_dir, 'test_data.csv')

    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)

    def create_test_csv(self, data, filename=None):
        """Helper method to create test CSV files"""
        if filename is None:
            filename = self.test_csv_path

        with open(filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['data'])
            for value in data:
                writer.writerow([value])

    def test_apply_function_single_value(self):
        """Test function application on single values"""
        # Test cases from specification
        self.assertEqual(apply_function(1), -4)
        self.assertEqual(apply_function(3), -14)
        self.assertEqual(apply_function(56), -279)
        self.assertEqual(apply_function(23), -114)
        self.assertEqual(apply_function(664), -3319)

    def test_apply_function_negative_values(self):
        """Test function application on negative values"""
        self.assertEqual(apply_function(-5), 26)
        self.assertEqual(apply_function(-10), 51)

    def test_apply_function_decimal_values(self):
        """Test function application on decimal values"""
        self.assertEqual(apply_function(1.5), -6.5)
        self.assertEqual(apply_function(2.5), -11.5)

    def test_apply_function_list(self):
        """Test function application on lists"""
        input_data = [1, 3, 56, 23, 664]
        expected = [-4, -14, -279, -114, -3319]
        result = apply_function(input_data)
        self.assertEqual(result, expected)

    def test_apply_function_empty_list(self):
        """Test function application on empty list"""
        result = apply_function([])
        self.assertEqual(result, [])

    def test_apply_function_single_element_list(self):
        """Test function application on single element list"""
        result = apply_function([10])
        self.assertEqual(result, [-49])

    def test_load_csv_valid_data(self):
        """Test loading valid CSV data"""
        test_data = [1, 3, 56, 23, 664]
        self.create_test_csv(test_data)

        result = load_csv(self.test_csv_path)
        self.assertEqual(result, test_data)

    def test_load_csv_empty_file(self):
        """Test loading empty CSV file"""
        self.create_test_csv([])
        result = load_csv(self.test_csv_path)
        self.assertEqual(result, [])

    def test_load_csv_file_not_found(self):
        """Test loading non-existent file"""
        with self.assertRaises(FileNotFoundError):
            load_csv('nonexistent.csv')

    def test_load_csv_invalid_data(self):
        """Test loading CSV with invalid data"""
        # Create CSV with invalid data
        with open(self.test_csv_path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['data'])
            writer.writerow([1])
            writer.writerow(['invalid'])
            writer.writerow([3])

        # Should skip invalid data and continue
        with self.assertLogs(level='WARNING') if hasattr(self, 'assertLogs') else self.subTest():
            result = load_csv(self.test_csv_path)
            self.assertEqual(result, [1, 3])

    def test_save_csv_valid_data(self):
        """Test saving valid data to CSV"""
        test_data = [1.5, -2.7, 3.14]
        output_path = os.path.join(self.test_dir, 'output.csv')

        save_csv(test_data, output_path)

        # Verify file was created and contains correct data
        self.assertTrue(os.path.exists(output_path))
        loaded_data = load_csv(output_path)
        self.assertEqual(loaded_data, test_data)

    def test_save_csv_empty_data(self):
        """Test saving empty data to CSV"""
        output_path = os.path.join(self.test_dir, 'empty.csv')
        save_csv([], output_path)

        self.assertTrue(os.path.exists(output_path))
        loaded_data = load_csv(output_path)
        self.assertEqual(loaded_data, [])

    def test_save_csv_create_directory(self):
        """Test that save_csv creates output directory if needed"""
        nested_dir = os.path.join(self.test_dir, 'new_folder', 'subfolder')
        output_path = os.path.join(nested_dir, 'output.csv')

        save_csv([1, 2, 3], output_path)

        self.assertTrue(os.path.exists(output_path))
        self.assertTrue(os.path.isdir(nested_dir))

    def test_display_data(self):
        """Test data display function"""
        test_data = [1, 2, 3]

        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output

        display_data(test_data)

        # Restore stdout
        sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
        self.assertIn('Data contents:', output)
        self.assertIn('[0]: 1', output)
        self.assertIn('[1]: 2', output)
        self.assertIn('[2]: 3', output)
        self.assertIn('Total items: 3', output)

    def test_display_empty_data(self):
        """Test displaying empty data"""
        captured_output = StringIO()
        sys.stdout = captured_output

        display_data([])

        sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
        self.assertIn('Total items: 0', output)

    def test_write_abstract_function(self):
        """Test writing abstract function file"""
        write_abstract_function(self.test_dir)

        func_path = os.path.join(self.test_dir, 'func.txt')
        self.assertTrue(os.path.exists(func_path))

        with open(func_path, 'r', encoding='utf-8') as file:
            content = file.read().strip()
            self.assertEqual(content, 'y=f1(x)')

    def test_write_abstract_function_create_directory(self):
        """Test that write_abstract_function creates directory if needed"""
        new_dir = os.path.join(self.test_dir, 'new_output')
        write_abstract_function(new_dir)

        func_path = os.path.join(new_dir, 'func.txt')
        self.assertTrue(os.path.exists(func_path))


class TestIntegration(unittest.TestCase):
    """Integration tests for complete data processing workflow"""

    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.input_dir = os.path.join(self.test_dir, 'input')
        self.output_dir = os.path.join(self.test_dir, 'output')
        os.makedirs(self.input_dir)

    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)

    def test_end_to_end_processing(self):
        """Test complete data processing pipeline"""
        # Create input data
        input_data = [1, 3, 56, 23, 664]
        expected_output = [-4, -14, -279, -114, -3319]

        input_csv = os.path.join(self.input_dir, 'data.csv')
        with open(input_csv, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['data'])
            for value in input_data:
                writer.writerow([value])

        # Process data
        from func import process_data
        result = process_data(self.input_dir, self.output_dir)

        # Verify successful processing
        self.assertEqual(result, 0)

        # Verify output files exist
        output_csv = os.path.join(self.output_dir, 'data.csv')
        func_txt = os.path.join(self.output_dir, 'func.txt')
        self.assertTrue(os.path.exists(output_csv))
        self.assertTrue(os.path.exists(func_txt))

        # Verify output data
        output_data = load_csv(output_csv)
        self.assertEqual(output_data, expected_output)

        # Verify func.txt content
        with open(func_txt, 'r', encoding='utf-8') as file:
            content = file.read().strip()
            self.assertEqual(content, 'y=f1(x)')


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestF1Functions))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return exit code
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)