<?php
session_start();

// Default messages and variables
$registrationError = "";
$registrationCsrfToken = "";
$loginError = "";
$loginSuccess = $_SESSION["account_deleted_message"] ?? "";
$profileError = "";
$profileSuccess = "";
$profileUser = null;
$profileCsrfToken = "";
$name = "";
$email = "";
$loginEmail = "";

// Get the requested page
$page = $_GET["page"] ?? "generator";

// Check if the requested page exists
// if (!in_array($page, [
//     "generator",
//     "strength",
//     "emailchecker",
//     "filechecker",
//     "register",
//     "login",
//     "profile",
//     "verify_otp"
// ])) {
//     $page = "generator";
// }

// Remove account deletion message after displaying it
unset($_SESSION["account_deleted_message"]);

// Registration CSRF token
if ($page == "register") {
    if (!isset($_SESSION["registration_csrf_token"])) {
        $_SESSION["registration_csrf_token"] = bin2hex(random_bytes(32));
    }

    $registrationCsrfToken = $_SESSION["registration_csrf_token"];
}

// // Protect profile page
// if ($page == "profile" && !isset($_SESSION["user_id"])) {
//     $_SESSION["redirect_after_login"] = "profile";
//     header("Location: index.php?page=login");
//     exit;
// }

// Protect security tools from users who are not logged in
if (
    $_SERVER["REQUEST_METHOD"] == "POST" &&
    in_array($page, ["generator", "strength", "filechecker", "emailchecker"]) &&
    !isset($_SESSION["user_id"])
) {
    $_SESSION["redirect_after_login"] = $page;
    header("Location: index.php?page=login");
    exit;
}

// Handle form submissions
if ($page == "register") {

    require __DIR__ . "/components/register_handler.php";
} elseif ($page == "verify_otp") {

    require __DIR__ . "/components/verify_otp_handler.php";
} elseif ($page == "login" && $_SERVER["REQUEST_METHOD"] == "POST") {

    require __DIR__ . "/components/login_handler.php";
} elseif ($page == "profile") {

    if (!isset($_SESSION["profile_csrf_token"])) {
        $_SESSION["profile_csrf_token"] = bin2hex(random_bytes(32));
    }

    $profileCsrfToken = $_SESSION["profile_csrf_token"];

    require __DIR__ . "/components/profile_handler.php";
}
?>

<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Total Security</title>

    <link rel="stylesheet" href="styles/index.css?v=12">
    <link rel="stylesheet" href="styles/header.css?v=17">
    <link rel="stylesheet" href="styles/navbar.css?v=1">
    <link rel="stylesheet" href="styles/generator.css?v=6">
    <link rel="stylesheet" href="styles/strength.css?v=13">
    <link rel="stylesheet" href="styles/filechecker.css?v=6">
    <link rel="stylesheet" href="styles/footer.css?v=10">
    <link rel="stylesheet" href="styles/register.css?v=2">
    <link rel="stylesheet" href="styles/login.css?v=1">
    <link rel="stylesheet" href="styles/profile.css?v=2">
    <link rel="stylesheet" href="styles/emailchecker.css?v=1">

</head>

<body>

    <?php include("components/header.php"); ?>

    <main class="main-content">

        <?php

        if ($page == "generator") {
            include("pages/generator.php");
        } elseif ($page == "strength") {
            include("pages/strength.php");
        } elseif ($page == "filechecker") {
            include("pages/filechecker.php");
        } elseif ($page == "emailchecker") {
            include("pages/emailchecker.php");
        } elseif ($page == "register") {
            include("pages/register.php");
        } elseif ($page == "verify_otp") {
            include("pages/verify_otp.php");
        } elseif ($page == "login") {
            include("pages/login.php");
        } elseif ($page == "profile") {
            include("pages/profile.php");
        }

        ?>

    </main>

    <?php include("components/footer.php"); ?>

</body>

</html>