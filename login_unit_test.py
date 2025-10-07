import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class LoginDatabaseValidationTest(unittest.TestCase):
    """
    Tests UI components based on the provided PHP HTML structure.
    """
    
    # --- Configuration ---
    BASE_URL = "http://localhost/student" 
    
    # Credentials used for testing (Must correspond to data in sms_db -> users table)
    # Ensure 'shk123' user exists with a correctly hashed password for the successful test!
    VALID_USERNAME = "asdfg"
    VALID_PASSWORD = "asdfg"
    
    # Invalid test case (assuming shk123 user exists, but password is wrong)
    INVALID_PASSWORD = "wrongpassword" 
    
    # --- Setup and Teardown ---

    def setUp(self):
        """Initial setup before each test case."""
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 10)
        self.driver.get(f"{self.BASE_URL}/login.php")
        print(f"\nNavigated to: {self.driver.current_url}")

    def tearDown(self):
        """Cleanup after each test case."""
        # Optional: Add code to clean up session or cookies if needed
        self.driver.quit()

    def perform_login(self, username, password):
        """Helper function to find elements and perform the login action."""
        
        # 1. Locate and enter Username using the 'name' attribute
        username_input = self.wait.until(EC.presence_of_element_located((By.NAME, "username")))
        username_input.send_keys(username)
        
        # 2. Locate and enter Password using the 'name' attribute
        self.driver.find_element(By.NAME, "password").send_keys(password)
        
        # 3. Locate and click Login Button using the 'tag name'
        self.driver.find_element(By.TAG_NAME, "button").click()

    # ----------------------------------------------------------------------
    # --- Test Case 1: Successful Login (DB Match) ---
    # ----------------------------------------------------------------------
    def test_successful_login_db_check(self):
        """Verify login with valid credentials (shk123 / shk123)."""
        
        print("Running: Successful Login Test (Implicit DB Check)")
        self.perform_login(self.VALID_USERNAME, self.VALID_PASSWORD)
        
        # Verification: Assert successful login by checking the URL redirect
        success_url = f"{self.BASE_URL}/dashboard.php"
        
        # Wait until the URL changes to the dashboard
        self.wait.until(EC.url_to_be(success_url))
        
        self.assertEqual(self.driver.current_url, success_url, 
                         "Test Failed: Valid login did not redirect to dashboard.")
        
        print(f"Test Passed: Successfully logged in as {self.VALID_USERNAME}.")


    # ----------------------------------------------------------------------
    # --- Test Case 2: Failed Login - Invalid Password ---
    # ----------------------------------------------------------------------
    def test_failed_login_invalid_password(self):
        """Verify login with invalid password (User exists, but password hash mismatches)."""
        
        print("Running: Failed Login Test (Invalid Password)")
        # Attempt login with valid user but invalid password
        self.perform_login(self.VALID_USERNAME, self.INVALID_PASSWORD) 
        
        # Verification: Assert the user remains on the login page (no redirect)
        self.assertIn("/login.php", self.driver.current_url, 
                      "Test Failed: Invalid password redirected away from login page.")
        
        # Verification: Assert that the specific PHP error message is displayed
        # The PHP script outputs error with class='error-msg'
        error_message_element = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "error-msg")))
        
        # The PHP logic sets $error = "Invalid password." for this case.
        expected_error = "Invalid password." 
        self.assertIn(expected_error, error_message_element.text, 
                      "Test Failed: Error message for invalid password was incorrect or missing.")
        
        print("Test Passed: Invalid password correctly rejected.")

    # ----------------------------------------------------------------------
    # --- Test Case 3: Failed Login - User Not Found ---
    # ----------------------------------------------------------------------
    def test_failed_login_user_not_found(self):
        """Verify login with a non-existent user."""
        
        print("Running: Failed Login Test (User Not Found)")
        non_existent_username = "nonexistentuser123"
        
        # Attempt login with a user that should not exist in the database
        self.perform_login(non_existent_username, self.VALID_PASSWORD) 
        
        # Verification: Assert the user remains on the login page
        self.assertIn("/login.php", self.driver.current_url, 
                      "Test Failed: Non-existent user redirected away from login page.")
        
        # Verification: Assert that the specific PHP error message is displayed
        error_message_element = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "error-msg")))
        
        # The PHP logic sets $error = "User not found." for this case.
        expected_error = "User not found."
        self.assertIn(expected_error, error_message_element.text, 
                      "Test Failed: Error message for non-existent user was incorrect or missing.")
        
        print("Test Passed: Non-existent user correctly rejected.")

if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)