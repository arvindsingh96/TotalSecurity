
<?php

use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;

require_once __DIR__ . "/../../PHPMailer-master/src/Exception.php";
require_once __DIR__ . "/../../PHPMailer-master/src/PHPMailer.php";
require_once __DIR__ . "/../../PHPMailer-master/src/SMTP.php";

$mail = new PHPMailer(true);

try {
    $mail->isSMTP();
    $mail->Host = "smtp.gmail.com";
    $mail->SMTPAuth = true;

    $mail->Username = getenv("SMTP_USERNAME") ?: "";
    $mail->Password = getenv("SMTP_PASSWORD") ?: "";

    $mail->SMTPSecure = PHPMailer::ENCRYPTION_STARTTLS;
    $mail->Port = 587;

    $mail->setFrom(getenv("SMTP_FROM_ADDRESS") ?: $mail->Username, "Total Security");
    $mail->addAddress($_SESSION["email"]);

    $mail->Subject = "Email Verification OTP";
    $mail->Body = "Your OTP is: " . $_SESSION["otp"] .
        "\nIt is valid for 5 minutes.";

    $mail->send();

    header("Location: index.php?page=verify_otp");
    exit;
} catch (Exception $e) {
    echo "Email could not be sent: " . $mail->ErrorInfo;
}
