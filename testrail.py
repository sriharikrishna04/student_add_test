#!/usr/bin/env python3
"""
PHP Login/Register Application Test Script
Integrated with TestRail.
Uses explicit waits for improved stability.
"""

import time
import requests
import os # Import os for environment variables (recommended practice)
import sys # Import sys to exit the script on failure
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# =====================================================
# Configuration Constants
# =====================================================

# TestRail Configuration
# NOTE: It is strongly recommended to use os.environ to load these credentials
# from environment variables rather than hardcoding them.
TESTRAIL_BASE_URL = "https://studentdb.testrail.io"
TESTRAIL_USER = "sriharikrishnacbe04@gmail.com"
# Use a placeholder for the API key in shared code. Load securely in practice.
TESTRAIL_API_KEY = "2Bl1F/HZEkEzup23P7lm-MrxvLHExKfBrS58ja5.G"
TESTRAIL_RUN_ID = 1 # Update based on actual Run ID (R1 in screenshot)

# Application Configuration
BASE_APP_URL = "http://localhost/student"
WAIT_TIMEOUT = 10 # Default wait time for Selenium explicit waits

# Mapping of test cases in TestRail (Confirmed by image_f7be0c.png)
CASE_IDS = {
    "register_valid": 6,   # C6
    "register_invalid": 7, # C7
    "login_valid": 4,      # C4
    "login_invalid": 5     # C5
}

# =====================================================
# TestRail Client
# =====================================================
class TestRailClient:
    """Handles communication with the TestRail API."""
    def __init__(self, base_url, user, api_key, run_id):
        self.base_url = base_url.rstrip('/')
        self.user = user
        self.api_key = api_key
        self.run_id = run_id
        self.headers = {'Content-Type': 'application/json'}
        self.auth = (self.user, self.api_key)

    def check_api_connection(self):
        """Attempts a simple API call to verify credentials and connection."""
        print("🔍 Checking TestRail API connection...")
        test_url = f"{self.base_url}/index.php?/api/v2/get_user_by_email&email={self.user}"
        try:
            response = requests.get(test_url, auth=self.auth, headers=self.headers)
            if response.status_code == 200:
                print(f"✅ TestRail connection successful for user: {response.json().get('name')}")
                return True
            else:
                print(f"❌ TestRail connection failed. Status Code: {response.status_code}")
                if response.status_code == 401 or response.status_code == 403:
                    print("\n🛑 AUTHENTICATION/PERMISSION ERROR (403/401 Forbidden):")
                    print("   Please verify the following steps:")
                    print(f"   1. Ensure the API Key ({self.api_key[:8]}...) is correct.")
                    print(f"   2. Ensure the User Email ({self.user}) is correct.")
                    print("   3. In TestRail, check if 'Enable API' is checked in your user settings.")
                    print("   4. The API Key may have expired or been revoked.")
                else:
                    print(f"   Raw response: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ TestRail connection failed: {e}")
            return False

    def add_result_for_case(self, case_id, status_id, comment=''):
        """Adds a test result to the specified case in TestRail."""
        url = f"{self.base_url}/index.php?/api/v2/add_result_for_case/{self.run_id}/{case_id}"
        payload = {"status_id": status_id, "comment": comment}
        try:
            response = requests.post(url, json=payload, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            print(f"✅ Reported result to TestRail: case_id={case_id}, status_id={status_id}")
        except Exception as e:
            print(f"❌ Failed to report result to TestRail: {str(e)}")


# Initialize TestRail Client with constants
testrail_client = TestRailClient(
    base_url=TESTRAIL_BASE_URL,
    user=TESTRAIL_USER,
    api_key=TESTRAIL_API_KEY,
    run_id=TESTRAIL_RUN_ID
)

# =====================================================
# WebDriver Setup
# Removed redundant driver initialization outside this function
# =====================================================
def setup_chrome_driver():
    """Initializes and configures the Selenium Chrome driver."""
    print("Initializing Chrome Driver...")
    options = Options()
    options.add_argument("--start-maximized")
    # Using implicitly_wait is fine, but explicit waits are generally better for assertions.
    # We will use explicit waits (WebDriverWait) in the test functions.
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.implicitly_wait(5) # Shorter implicit wait
    return driver

# =====================================================
# Helper Functions
# =====================================================
def wait_for_url_change(driver, old_url, timeout=WAIT_TIMEOUT):
    """Waits until the current URL changes from the old URL."""
    return WebDriverWait(driver, timeout).until(
        EC.url_changes(old_url)
    )

def wait_for_page_source_text(driver, text, timeout=WAIT_TIMEOUT):
    """Waits until the specified text appears in the page source."""
    return WebDriverWait(driver, timeout).until(
        lambda d: text in d.page_source
    )


# =====================================================
# Tests
# =====================================================
def register_valid_test(driver, username, password):
    print("\n🔐 Running Register Valid Test...")
    case_id = CASE_IDS["register_valid"]
    try:
        register_url = f"{BASE_APP_URL}/register.php"
        driver.get(register_url)
        
        # Find elements
        username_field = driver.find_element(By.NAME, "username")
        password_field = driver.find_element(By.NAME, "password")
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        # Perform registration
        username_field.send_keys(username)
        password_field.send_keys(password)
        submit_button.click()

        # Wait for redirection to login page (assuming successful register redirects to login.php)
        wait_for_url_change(driver, register_url)

        # Check if the redirection was successful and landed on a 'login' related page
        if "login" in driver.current_url.lower():
            testrail_client.add_result_for_case(case_id, 1, f"Register valid test passed. New user: {username}")
        else:
            raise Exception(f"Register did not redirect to login page. Current URL: {driver.current_url}")
    except Exception as e:
        testrail_client.add_result_for_case(case_id, 5, f"Register valid test failed: {str(e)}")

def register_invalid_test(driver):
    print("\n⚠️ Running Register Invalid Test (Empty Fields)...")
    case_id = CASE_IDS["register_invalid"]
    try:
        register_url = f"{BASE_APP_URL}/register.php"
        driver.get(register_url)
        
        # Submit empty fields
        driver.find_element(By.NAME, "username").send_keys("")
        driver.find_element(By.NAME, "password").send_keys("")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        # Wait for the specific validation error message to appear in the page source
        validation_message = "Please fill in all fields" # Assuming this is the expected error text
        wait_for_page_source_text(driver, validation_message)

        if validation_message in driver.page_source:
            testrail_client.add_result_for_case(case_id, 1, "Register invalid test passed: Error message displayed.")
        else:
            raise Exception("Register accepted invalid input or did not display the expected error message.")
    except Exception as e:
        testrail_client.add_result_for_case(case_id, 5, f"Register invalid test failed: {str(e)}")

def login_valid_test(driver, username, password):
    print("\n🔐 Running Login Valid Test...")
    case_id = CASE_IDS["login_valid"]
    try:
        login_url = f"{BASE_APP_URL}/login.php"
        driver.get(login_url)
        
        # Find elements
        username_field = driver.find_element(By.NAME, "username")
        password_field = driver.find_element(By.NAME, "password")
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        # Perform login
        username_field.send_keys(username)
        password_field.send_keys(password)
        submit_button.click()
        
        # Wait for redirection to dashboard (assuming successful login redirects to index.php or dashboard.php)
        wait_for_url_change(driver, login_url)

        # Check for expected success indicators (e.g., presence of "dashboard" text or redirection away from login page)
        if "dashboard" in driver.page_source.lower() or "index.php" in driver.current_url.lower():
            testrail_client.add_result_for_case(case_id, 1, f"Login valid test passed for user: {username}")
        else:
            raise Exception(f"Login failed to redirect to dashboard. Current URL: {driver.current_url}")
    except Exception as e:
        testrail_client.add_result_for_case(case_id, 5, f"Login valid test failed: {str(e)}")

def login_invalid_test(driver):
    print("\n⚠️ Running Login Invalid Test (Bad Credentials)...")
    case_id = CASE_IDS["login_invalid"]
    try:
        login_url = f"{BASE_APP_URL}/login.php"
        driver.get(login_url)
        
        # Attempt to login with non-existent user
        driver.find_element(By.NAME, "username").send_keys("shk123")
        driver.find_element(By.NAME, "password").send_keys("shk123")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Wait for the invalid credential message
        error_message = "invalid" # Assuming page displays "Invalid username or password" or similar
        wait_for_page_source_text(driver, error_message)

        if error_message in driver.page_source.lower():
            testrail_client.add_result_for_case(case_id, 1, "Login invalid test passed: Error message displayed for bad credentials.")
        else:
            raise Exception("Login accepted invalid credentials or did not display error.")
    except Exception as e:
        testrail_client.add_result_for_case(case_id, 5, f"Login invalid test failed: {str(e)}")

# =====================================================
# Runner
# =====================================================
def run_php_tests():
    """Main function to run all tests."""
    
    # Pre-flight check for TestRail API connection
    if not testrail_client.check_api_connection():
        print("\n🛑 CRITICAL ERROR: TestRail API check failed. Aborting tests.")
        sys.exit(1) # Exit the script if API connection fails

    driver = setup_chrome_driver()
    try:
        # Generate a unique username based on current time
        new_user = f"user_{int(time.time())}"
        password = "test_password_123"

        # --- Registration Tests ---
        register_valid_test(driver, new_user, password)
        register_invalid_test(driver)

        # --- Login Tests ---
        # Note: Must use the dynamically registered user for the valid login test
        login_valid_test(driver, new_user, password)
        login_invalid_test(driver)

    finally:
        print("\nTests complete. Quitting driver.")
        driver.quit()

if __name__ == "__main__":
    print(f"⚠️ Make sure your PHP app is running at {BASE_APP_URL}/")
    input("Press Enter to start testing...")
    run_php_tests()
