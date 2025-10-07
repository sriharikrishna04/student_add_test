<?php
// Database connection
$conn = new mysqli("localhost", "root", "", "sms_db");
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

$success = $error = "";

// Only process if form is submitted
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $username = isset($_POST['username']) ? trim($_POST['username']) : "";
    $password = isset($_POST['password']) ? trim($_POST['password']) : "";

    if (!empty($username) && !empty($password)) {
        // Limit lengths to match DB schema
        // Note: Hash requires up to 255 chars, plaintext user input is safe at 50/100
        $username = substr($username, 0, 50);

        // --- PASSWORD HASHING IMPLEMENTATION ---
        // 1. Generate the secure hash of the user's password
        $hashed_password = password_hash($password, PASSWORD_DEFAULT);
        
        // Check if hashing failed
        if ($hashed_password === false) {
             $error = "A server error occurred during password processing.";
        } else {
             // Prevent duplicate usernames
             $checkUser = $conn->prepare("SELECT user_id FROM users WHERE username = ?");
             if ($checkUser === false) {
                 $error = "Database error (select): " . $conn->error;
             } else {
                 $checkUser->bind_param("s", $username);
                 $checkUser->execute();
                 $checkUser->store_result();

                 if ($checkUser->num_rows > 0) {
                     $error = "Username already exists. Please choose another.";
                 } else {
                     // 2. Insert the HASHED password into the database
                     $stmt = $conn->prepare("INSERT INTO users (username, password) VALUES (?, ?)");
                     if ($stmt === false) {
                         $error = "Database error (insert): " . $conn->error;
                     } else {
                         // Bind the HASHED password
                         $stmt->bind_param("ss", $username, $hashed_password); 
                         if ($stmt->execute()) {
                             $success = "Registration successful. <a href='login.php'>Login Here</a>";
                         } else {
                             $error = "Error: " . $stmt->error;
                         }
                         $stmt->close();
                     }
                 }
                 $checkUser->close();
             }
        }
    } else {
        $error = "Please fill in all fields.";
    }
}

$conn->close();
?>

<!DOCTYPE html>
<html>
<head>
    <title>Register</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="auth-container">
    <h2>Register</h2>
    <?php if (!empty($error)) echo "<p class='error-msg'>$error</p>"; ?>
    <?php if (!empty($success)) echo "<p class='success-msg'>$success</p>"; ?>
    
    <form method="POST" action="">
        <input type="text" name="username" placeholder="Username" required>
        <input type="password" name="password" placeholder="Password" required>
        <button type="submit">Register</button>
    </form>
    
    <p>Already have an account? <a href="login.php">Login Here</a></p>
</div>
</body>
</html>
