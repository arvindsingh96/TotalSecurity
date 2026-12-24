<?php
require_once __DIR__ . "/../../database/db.php";

$profileSuccess = $_SESSION["profile_message"] ?? "";
unset($_SESSION["profile_message"]);

try {
    $userQuery = $db->prepare("
        SELECT id, name, email, password_hash
        FROM users
        WHERE id = :id
    ");
    $userQuery->execute([":id" => $_SESSION["user_id"]]);
    $profileUser = $userQuery->fetch(PDO::FETCH_ASSOC);

    if ($profileUser === false) {
        unset($_SESSION["user_id"], $_SESSION["user_name"]);
        header("Location: index.php?page=login", true, 303);
        exit;
    }

    if ($_SERVER["REQUEST_METHOD"] !== "POST") {
        return;
    }

    $submittedToken = $_POST["csrf_token"] ?? "";
    if (
        !is_string($submittedToken)
        || !hash_equals($_SESSION["profile_csrf_token"], $submittedToken)
    ) {
        $profileError = "Your request could not be verified. Please reload the page and try again.";
        return;
    }

    $action = $_POST["action"] ?? "";

    if ($action === "change_email") {
        $currentPassword = $_POST["current_password"] ?? "";
        if (!is_string($currentPassword) || !password_verify($currentPassword, $profileUser["password_hash"])) {
            $profileError = "Your current password is incorrect.";
            return;
        }

        $newEmail = $_POST["email"] ?? "";
        if (!is_string($newEmail)) {
            $profileError = "Enter a valid email address.";
            return;
        }

        $newEmail = trim($newEmail);
        if (!filter_var($newEmail, FILTER_VALIDATE_EMAIL)) {
            $profileError = "Enter a valid email address.";
            return;
        }

        if ($newEmail === $profileUser["email"]) {
            $profileError = "That is already your current email address.";
            return;
        }

        $emailCheck = $db->prepare("SELECT id FROM users WHERE email = :email");
        $emailCheck->execute([":email" => $newEmail]);
        if ($emailCheck->fetchColumn() !== false) {
            $profileError = "An account with this email address already exists.";
            return;
        }

        $updateEmail = $db->prepare("UPDATE users SET email = :email WHERE id = :id");
        $updateEmail->execute([
            ":email" => $newEmail,
            ":id" => $profileUser["id"]
        ]);
        $_SESSION["profile_message"] = "Your email address has been updated.";
    } elseif ($action === "change_password") {
        $currentPassword = $_POST["current_password"] ?? "";
        if (!is_string($currentPassword) || !password_verify($currentPassword, $profileUser["password_hash"])) {
            $profileError = "Your current password is incorrect.";
            return;
        }

        $newPassword = $_POST["new_password"] ?? "";
        $confirmPassword = $_POST["confirm_password"] ?? "";

        if (!is_string($newPassword) || !is_string($confirmPassword)) {
            $profileError = "Enter and confirm your new password.";
            return;
        }

        if (strlen($newPassword) < 8) {
            $profileError = "Your new password must be at least 8 characters long.";
            return;
        }

        if ($newPassword !== $confirmPassword) {
            $profileError = "The new passwords do not match.";
            return;
        }

        $passwordHash = password_hash($newPassword, PASSWORD_DEFAULT);
        $updatePassword = $db->prepare("UPDATE users SET password_hash = :password_hash WHERE id = :id");
        $updatePassword->execute([
            ":password_hash" => $passwordHash,
            ":id" => $profileUser["id"]
        ]);
        $_SESSION["profile_message"] = "Your password has been updated.";
    } elseif ($action === "delete_account") {
        $deleteUser = $db->prepare("DELETE FROM users WHERE id = :id");
        $deleteUser->execute([":id" => $profileUser["id"]]);
        if ($deleteUser->rowCount() !== 1) {
            $profileError = "We could not delete your account. Please try again.";
            return;
        }

        unset(
            $_SESSION["user_id"],
            $_SESSION["user_name"],
            $_SESSION["profile_csrf_token"]
        );
        $_SESSION["account_deleted_message"] = "Your account has been deleted.";
        session_regenerate_id(true);
        header("Location: index.php?page=login", true, 303);
        exit;
    } else {
        $profileError = "Choose a valid profile action.";
        return;
    }

    header("Location: index.php?page=profile", true, 303);
    exit;
} catch (PDOException $exception) {
    error_log("User profile operation failed: " . $exception->getMessage());
    $profileError = "We could not update your profile. Please try again.";
}
