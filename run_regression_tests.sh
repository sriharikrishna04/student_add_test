#!/bin/bash

# ==============================================================================
# Regression Test Suite Runner for Student Auth System
# ==============================================================================
# This script executes all existing unit and integration tests to ensure that
# recent code changes (like implementing hashing) have not introduced bugs
# into previously working functionality.
#
# NOTE: The PYTHON_EXEC path MUST match the location of the Python interpreter
# where 'selenium' and 'mysql-connector-python' are installed (the pyenv path).
# ==============================================================================

# 1. Define the correct Python executable path (the one that worked in your previous step)
PYTHON_EXEC="/c/Users/sriha/.pyenv/pyenv-win/versions/3.11.0a4/python.exe"
TEST_DIR="c:/xampp/htdocs/student"

echo "=========================================================="
echo "    STARTING REGRESSION TEST SUITE"
echo "=========================================================="
echo ""

# --- Test Group 1: Unit Tests (Isolated Login Functionality) ---
echo "--- Running Login Unit Tests (login_unit_test.py) ---"
# This checks the login logic's edge cases: success, invalid password, user not found.
# The '2>&1' redirects stderr to stdout so we see all selenium output
"$PYTHON_EXEC" "$TEST_DIR/login_unit_test.py" 2>&1
UNIT_TEST_EXIT_CODE=$?
echo ""

# --- Test Group 2: Integration Test (Full User Lifecycle) ---
echo "--- Running Auth Integration Test (integration_test.py) ---"
# This checks if Registration correctly integrates with Login (hashing check).
"$PYTHON_EXEC" "$TEST_DIR/integration_test.py" 2>&1
INTEGRATION_TEST_EXIT_CODE=$?
echo ""

echo "=========================================================="
echo "    REGRESSION TEST SUMMARY"
echo "=========================================================="

if [ $UNIT_TEST_EXIT_CODE -eq 0 ] && [ $INTEGRATION_TEST_EXIT_CODE -eq 0 ]; then
    echo "SUCCESS: All regression tests passed (Unit & Integration)."
    echo "The recent changes are safe."
else
    echo "FAILURE: One or more regression tests failed."
fi

echo "Unit Test Exit Code: $UNIT_TEST_EXIT_CODE"
echo "Integration Test Exit Code: $INTEGRATION_TEST_EXIT_CODE"
echo "=========================================================="
