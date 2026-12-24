<?php
require_once __DIR__ . "/../../config/xposedornot.php";

$result = null;
$email = "";
$error = "";

if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $emailInput = $_POST["email"] ?? "";
    $email = is_string($emailInput) ? trim($emailInput) : "";

    if (filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $result = checkEmailBreach($email);
        if ($result === false) {
            $error = "The email breach service is currently unavailable. Please try again later.";
        }
    } else {
        $error = "Please enter a valid email address.";
    }
}
?>

<section class="emailchecker-container" aria-labelledby="emailchecker-title">
    <div class="emailchecker-intro">
        <h1 id="emailchecker-title">Email Breach Checker</h1>
        <p>Check whether an email address appears in known data breaches.</p>
    </div>

    <?php if ($error !== ""): ?>
        <p class="emailchecker-message emailchecker-message--error" role="alert">
            <?php echo htmlspecialchars($error, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <form class="emailchecker-form" method="POST" action="index.php?page=emailchecker">
        <div class="emailchecker-field">
            <label for="emailchecker-email">Email address</label>
            <input
                type="email"
                id="emailchecker-email"
                name="email"
                value="<?php echo htmlspecialchars($email, ENT_QUOTES, "UTF-8"); ?>"
                autocomplete="email"
                required>
        </div>

        <button type="submit">Check Email</button>
    </form>

    <?php if (is_array($result)): ?>
        <?php
        $breaches = $result["breaches"][0] ?? [];
        $breaches = is_array($breaches) ? $breaches : [];
        $breaches = array_values(array_filter($breaches, "is_scalar"));
        $displayBreaches = array_slice($breaches, 0, 10);
        ?>

        <?php if ($displayBreaches !== []): ?>
            <div class="emailchecker-results" role="status">
                <div class="emailchecker-results__heading">
                    <h2>Email found in data breaches</h2>
                    <span class="emailchecker-results__badge">
                        <?php echo count($breaches); ?> found
                    </span>
                </div>
                <p class="emailchecker-results__summary">
                    Showing <?php echo count($displayBreaches); ?> of <?php echo count($breaches); ?> results.
                </p>
                <ol class="emailchecker-results__list">
                    <?php foreach ($displayBreaches as $breach): ?>
                        <li><?php echo htmlspecialchars((string) $breach, ENT_QUOTES, "UTF-8"); ?></li>
                    <?php endforeach; ?>
                </ol>
            </div>
        <?php else: ?>
            <div class="emailchecker-results" role="status">
                <h2>No breaches found</h2>
                <p>No known breach records were returned for this email address.</p>
            </div>
        <?php endif; ?>
    <?php endif; ?>
</section>