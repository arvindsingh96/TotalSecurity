
<?php
require_once __DIR__ . "/../../database/db.php";

$registrationError = "";

if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $submittedToken = $_POST["csrf_token"] ?? "";
    $nameInput = $_POST["name"] ?? "";
    $emailInput = $_POST["email"] ?? "";
    $password = $_POST["password"] ?? "";
    $confirmPassword = $_POST["confirm_password"] ?? "";

    $name = is_string($nameInput) ? trim($nameInput) : "";
    $email = is_string($emailInput) ? trim($emailInput) : "";

    if (
        !is_string($submittedToken)
        || !isset($_SESSION["registration_csrf_token"])
        || !hash_equals($_SESSION["registration_csrf_token"], $submittedToken)
    ) {
        $registrationError = "Your registration form expired. Please try again.";
    } elseif (
        !is_string($password)
        || !is_string($confirmPassword)
        || $name == ""
        || !filter_var($email, FILTER_VALIDATE_EMAIL)
    ) {
        $registrationError = "Enter valid details.";
    } elseif (strlen($password) < 8) {
        $registrationError = "Password must contain at least 8 characters.";
    } elseif ($password != $confirmPassword) {
        $registrationError = "Passwords do not match.";
    } else {

        $check = $db->prepare("SELECT id FROM users WHERE email = ?");
        $check->execute([$email]);

        if ($check->fetch()) {
            $registrationError = "Email already registered.";
        } else {

            // Generate OTP
            $otp = random_int(100000, 999999);

            // Store registration details
            $_SESSION["name"] = $name;
            $_SESSION["email"] = $email;
            $_SESSION["password"] = password_hash($password, PASSWORD_DEFAULT);
            $_SESSION["otp"] = $otp;
            $_SESSION["otp_expiry"] = time() + 300;

            // Send OTP email
            require __DIR__ . "/send_otp.php";
        }
    }
}
?>
