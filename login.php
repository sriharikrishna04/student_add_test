<?php
session_start();
// Database connection
$conn = new mysqli("localhost", "root", "", "sms_db");
if ($conn->connect_error) {
    // Note: In production, avoid exposing detailed errors like this
    die("Connection failed: " . $conn->connect_error);
}

$error = null;

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    // Sanitize user input before using it
    $username = trim($_POST['username']);
    $password = $_POST['password'];

    // --- SECURE LOGIN IMPLEMENTATION (Prepared Statement) ---
    // 1. Prepare the SQL statement to fetch the user record safely
    $stmt = $conn->prepare("SELECT password FROM users WHERE username = ?");
    
    if ($stmt) {
        $stmt->bind_param("s", $username);
        $stmt->execute();
        $result = $stmt->get_result();

        if ($result->num_rows === 1) {
            $user = $result->fetch_assoc();
            
            // 2. Verify the submitted password against the HASHED password from the database
            if (password_verify($password, $user['password'])) {
                $_SESSION['user'] = $username;
                $stmt->close();
                $conn->close();
                header("Location: dashboard.php");
                exit();
            } else {
                $error = "Invalid password.";
            }
        } else {
            $error = "User not found.";
        }
        $stmt->close();
    } else {
        $error = "Database query preparation failed: " . $conn->error;
    }
}

$conn->close();
?>

<!DOCTYPE html>
<html>
<head>
    <title>Login</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="auth-container">
    <h2>Login</h2>
    <?php if (isset($error)) { echo "<p class='error-msg'>$error</p>"; } ?>
    <form method="POST">
        <input type="text" name="username" placeholder="Username" required>
        <input type="password" name="password" placeholder="Password" required>
        <button type="submit">Login</button>
    </form>
    <p>Don't have an account? <a href="register.php">Register Here</a></p>
</div>
</body>
</html>
