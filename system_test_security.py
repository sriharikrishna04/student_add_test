import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class SystemSecurityAndUITest(unittest.TestCase):
    """
    Performs high-level system checks on the login page (login.php)
    to ensure all critical UI components are present and basic security
    features are implemented correctly.
    """

    # --- Configuration ---
    BASE_URL = "http://localhost/student"
    LOGIN_PAGE_URL = f"{BASE_URL}/login.php"

    # --- Setup and Teardown ---

    def setUp(self):
        """Initial setup before each test case."""
        # Note: We use a basic configuration here as we are only checking UI state,
        # not complex navigation or database interactions.
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        # Use a short wait time as we are mostly checking for immediate element presence
        self.wait = WebDriverWait(self.driver, 5)
        self.driver.get(self.LOGIN_PAGE_URL)

    def tearDown(self):
        """Cleanup after each test case."""
        self.driver.quit()

    # ----------------------------------------------------------------------
    # --- Test Case 1: Page Loading and Title Check ---
    # ----------------------------------------------------------------------
    def test_page_loads_and_has_title(self):
        """Verify the login page loads and has the correct title."""
        print("\nRunning: System Test - Page Load and Title Check")

        # 1. Check if the URL is correct
        self.assertEqual(self.driver.current_url, self.LOGIN_PAGE_URL,
                         "Test Failed: Did not land on the expected login page URL.")

        # 2. Check if the page title is correct
        self.assertEqual(self.driver.title, "Login",
                         "Test Failed: Page title is incorrect.")

        print("Test Passed: Login page loaded correctly with the title 'Login'.")

    # ----------------------------------------------------------------------
    # --- Test Case 2: All Critical UI Elements Presence ---
    # ----------------------------------------------------------------------
    def test_all_critical_elements_present(self):
        """Verify all critical elements (inputs, buttons, links) are visible."""
        print("\nRunning: System Test - Critical UI Elements Check")

        try:
            # 1. Username Input (name="username")
            self.wait.until(EC.visibility_of_element_located((By.NAME, "username")))

            # 2. Password Input (name="password")
            self.driver.find_element(By.NAME, "password")

            # 3. Login Button (type="submit")
            self.driver.find_element(By.TAG_NAME, "button")

            # 4. Register Link (a href="register.php")
            self.driver.find_element(By.XPATH, "//a[@href='register.php']")

            print("Test Passed: All critical UI elements (Username, Password, Login Button, Register Link) are present.")

        except Exception as e:
            self.fail(f"Test Failed: A critical element was not found on the page: {e}")

    # ----------------------------------------------------------------------
    # --- Test Case 3: Password Field Security Check ---
    # ----------------------------------------------------------------------
    def test_password_field_is_secure(self):
        """Verify the password input field has the type='password' attribute."""
        print("\nRunning: System Test - Password Field Security Check")

        password_input = self.wait.until(EC.presence_of_element_located((By.NAME, "password")))
        
        # Check the 'type' attribute value
        self.assertEqual(password_input.get_attribute("type"), "password",
                         "Test Failed: Password input field type is not 'password', compromising security.")
        
        print("Test Passed: Password input field is correctly set to type='password'.")


if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
