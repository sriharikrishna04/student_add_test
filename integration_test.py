import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time # Used for unique username generation
import mysql.connector # Required for clean up (using basic connector for demonstration)

# --- Database Cleanup Configuration (Adjust these values for your XAMPP setup) ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Your XAMPP MySQL password
    'database': 'sms_db'
}
# ---------------------------------------------------------------------------------

class AuthIntegrationTest(unittest.TestCase):
    """
    Tests the complete user journey: Registration -> Login.
    This validates that the register component correctly integrates with the
    database and the login component.
    """
    
    BASE_URL = "http://localhost/student" 
    
    def setUp(self):
        """Initial setup before each test case."""
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 10)
        
        # Generate a unique username based on the current time to prevent test collisions
        self.UNIQUE_USERNAME = f"int_test_user_{int(time.time())}"
        self.TEST_PASSWORD = "IntTestPassword123"
        print(f"\nSetting up Integration Test with User: {self.UNIQUE_USERNAME}")

    def tearDown(self):
        """Cleanup after each test case: Delete the test user from the database."""
        try:
            print(f"Cleaning up user: {self.UNIQUE_USERNAME}...")
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            
            # Using prepared statement for secure deletion
            sql = "DELETE FROM users WHERE username = %s"
            cursor.execute(sql, (self.UNIQUE_USERNAME,))
            
            conn.commit()
            print(f"Cleanup successful. Deleted {cursor.rowcount} row(s).")
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Cleanup failed: {e}")
            
        self.driver.quit()

    def perform_registration(self):
        """Helper function to navigate to register page and submit the form."""
        self.driver.get(f"{self.BASE_URL}/register.php")
        print(f"Navigated to: {self.driver.current_url}")

        username_input = self.wait.until(EC.presence_of_element_located((By.NAME, "username")))
        password_input = self.driver.find_element(By.NAME, "password")
        
        username_input.send_keys(self.UNIQUE_USERNAME)
        password_input.send_keys(self.TEST_PASSWORD)
        
        self.driver.find_element(By.TAG_NAME, "button").click()
        
        # Verification of Registration Success
        success_message = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "success-msg")))
        self.assertIn("Registration successful.", success_message.text)
        print("Step 1 Passed: New user successfully registered.")

    def perform_login(self):
        """Helper function to navigate to login page and submit the form."""
        self.driver.get(f"{self.BASE_URL}/login.php")
        print(f"Navigated to: {self.driver.current_url}")

        username_input = self.wait.until(EC.presence_of_element_located((By.NAME, "username")))
        self.driver.find_element(By.NAME, "password").send_keys(self.TEST_PASSWORD)
        username_input.send_keys(self.UNIQUE_USERNAME)
        
        self.driver.find_element(By.TAG_NAME, "button").click()
        
    # ----------------------------------------------------------------------
    # --- The Main Integration Test Case ---
    # ----------------------------------------------------------------------
    def test_full_auth_flow_integration(self):
        """
        Verify the entire integration: Registration (Hash) -> Database Storage -> Login (Verify)
        """
        print("Running: Full Auth Flow Integration Test (Register -> Login)")
        
        # Step 1: Register the new user
        self.perform_registration()
        
        # Step 2: Log in with the new user
        self.perform_login()
        
        # Step 3: Verification - Assert successful login by checking the URL redirect
        success_url = f"{self.BASE_URL}/dashboard.php"
        
        # Wait until the URL changes to the dashboard
        self.wait.until(EC.url_to_be(success_url))
        
        self.assertEqual(self.driver.current_url, success_url, 
                         "Test Failed: Login with newly registered user did not redirect to dashboard.")
        
        print("Step 3 Passed: Login successful. Full integration flow validated.")


if __name__ == '__main__':
    # NOTE: You must install the Python MySQL connector first: pip install mysql-connector-python
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
