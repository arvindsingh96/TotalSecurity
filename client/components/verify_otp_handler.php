
<?php

if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $enteredOTP = $_POST["otp"] ?? "";

    if (!isset($_SESSION["otp"])) {
        $otpError = "Please register again.";
    } elseif (!isset($_SESSION["otp_expiry"]) || time() > $_SESSION["otp_expiry"]) {
        $otpError = "OTP has expired. Please register again.";
    } elseif (is_string($enteredOTP) && hash_equals((string) $_SESSION["otp"], $enteredOTP)) {

        require_once __DIR__ . "/../../database/db.php";

        $name = $_SESSION["name"];
        $email = $_SESSION["email"];
        $password = $_SESSION["password"];

        $insert = $db->prepare("
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
        ");

        $insert->execute([$name, $email, $password]);

        // Clear temporary registration details
        unset($_SESSION["name"]);
        unset($_SESSION["email"]);
        unset($_SESSION["password"]);
        unset($_SESSION["otp"]);
        unset($_SESSION["otp_expiry"]);

        header("Location: index.php?page=login");
        exit;
    } else {
        $otpError = "Incorrect OTP. Please try again.";
    }
}
?>
