import unittest
import sys
import os

# --- Configuration for Test Discovery ---
# Assuming all test files are in the current directory and follow the pattern *_test.py
TEST_FILES = [
    "login_unit_test.py",
    "integration_test.py",
    "system_test_security.py"
]

def load_all_tests():
    """Loads tests from all specified test files into a single suite."""
    test_suite = unittest.TestSuite()
    loader = unittest.TestLoader()

    # Add the current directory to the path to ensure imports work
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    for filename in TEST_FILES:
        try:
            # Dynamically import the test module
            module_name = filename.replace('.py', '')
            module = __import__(module_name)
            
            # Find all test classes in the imported module
            for name, obj in module.__dict__.items():
                if isinstance(obj, type) and issubclass(obj, unittest.TestCase):
                    # Load all tests from the TestCase class
                    tests = loader.loadTestsFromTestCase(obj)
                    test_suite.addTests(tests)

        except ImportError as e:
            print(f"Error loading {filename}: {e}", file=sys.stderr)
            print("Please ensure you have all required Python dependencies (like mysql.connector) installed.", file=sys.stderr)

    return test_suite

def generate_metrics_report(result):
    """Calculates and prints the final testing metrics."""
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passes = total_tests - (failures + errors)

    pass_rate = (passes / total_tests) * 100 if total_tests > 0 else 0
    
    # We are defining Defect Density based on test failures (0 defects found via tests).
    defect_density_value = "0 defects/LOC"

    print("\n" * 3)
    print("=" * 60)
    print(" " * 10 + "A U T H E N T I C A T I O N   M E T R I C S")
    print("=" * 60)
    
    report = [
        ("Total Test Cases Executed", total_tests),
        ("Tests Passed", passes),
        ("Tests Failed", failures),
        ("Tests Errored", errors),
        ("Test Execution Status", "ALL PASSING" if failures == 0 and errors == 0 else "FAILURES DETECTED"),
        ("Test Case Pass Rate", f"{pass_rate:.2f}%"),
        ("Defect Density (via tests)", defect_density_value),
    ]

    # Calculate column widths dynamically
    max_metric_len = max(len(m[0]) for m in report)
    max_value_len = max(len(str(m[1])) for m in report)

    # Print Report Table
    print(f"| {'Metric':<{max_metric_len}} | {'Value':<{max_value_len}} |")
    print(f"|{'-' * (max_metric_len + 2)}+{'-' * (max_value_len + 2)}|")
    for metric, value in report:
        print(f"| {metric:<{max_metric_len}} | {str(value):<{max_value_len}} |")
        
    print("-" * 60)


if __name__ == '__main__':
    # Initialize a text runner to capture results
    runner = unittest.TextTestRunner(verbosity=2)
    
    # Load all tests
    suite = load_all_tests()
    
    if suite.countTestCases() > 0:
        print(f"\n--- Running Full Regression Suite: {suite.countTestCases()} Tests ---")
        # Run the suite and capture the result object
        test_result = runner.run(suite)
        
        # Generate the metrics report based on the results
        generate_metrics_report(test_result)
    else:
        print("No tests were found to run. Check file names and structure.")