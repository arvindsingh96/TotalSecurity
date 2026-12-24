
<?php
require_once __DIR__ . "/../../database/db.php";

$email = trim($_POST["email"]);
$password = $_POST["password"];

// Find user in database
$query = $db->prepare("
    SELECT id, name, password_hash
    FROM users
    WHERE email = :email
");

$query->execute([":email" => $email]);

$user = $query->fetch(PDO::FETCH_ASSOC);

// Check login details
if ($user && password_verify($password, $user["password_hash"])) {

    session_regenerate_id(true);

    $_SESSION["user_id"] = $user["id"];
    $_SESSION["user_name"] = $user["name"];

    header("Location: index.php?page=generator");
    exit;
} else {
    $loginError = "Incorrect email or password.";
}
