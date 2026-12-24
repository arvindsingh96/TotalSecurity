<?php
$password = "";
$lengthValid = false;
$uppercaseValid = false;
$lowercaseValid = false;
$numberValid = false;
$symbolValid = false;
$score = 0;
$strength = "";
$strengthClass = "";


$password = $_POST["password"] ?? "";

$lengthValid = strlen($password) >= 8;
$uppercaseValid = preg_match("/[A-Z]/", $password) == 1;
$lowercaseValid = preg_match("/[a-z]/", $password) == 1;
$numberValid = preg_match("/[0-9]/", $password) == 1;
$symbolValid = preg_match("/[^A-Za-z0-9]/", $password) == 1;

// typecasting changing value of boolean into int
$score = (int) $lengthValid
    + (int) $uppercaseValid
    + (int) $lowercaseValid
    + (int) $numberValid
    + (int) $symbolValid;

if ($score <= 2) {
    $strength = "Weak";
    $strengthClass = "weak";
} elseif ($score <= 4) {
    $strength = "Medium";
    $strengthClass = "medium";
} else {
    $strength = "Strong";
    $strengthClass = "strong";
}


?>

<section class="strength-container" aria-labelledby="strength-title">
    <div class="strength-intro">
        <h1 id="strength-title">Password Strength Checker</h1>
        <p>Test your password against five simple security rules.</p>
    </div>

    <form method="POST" class="strength-form" data-login-required>
        <label for="password">Enter your password</label>

        <div class="password-input">
            <input
                type="text"
                id="password"
                name="password"
                placeholder="Type a password to check"
                value="<?php echo $password; ?>"
                required>

        </div>

        <button type="submit" class="check-button">Check Strength</button>
    </form>

    <?php if ($_SERVER["REQUEST_METHOD"] === "POST"): ?>
        <div class="strength-result">
            <div class="result-heading">


                <h2 class="<?php echo $strengthClass; ?>">
                    <?php echo $strength; ?>
                </h2>


            </div>

            <div class="strength-meter">
                <span class="<?php echo $strengthClass; ?>" style="width: <?php echo $score * 20; ?>%;"></span>
            </div>



            <div class="requirements">


                <p class="<?php echo $lengthValid ? "valid" : "invalid"; ?>">
                    ● At least 8 characters
                </p>
                <p class="<?php echo $uppercaseValid ? "valid" : "invalid"; ?>">
                    ● Uppercase
                </p>
                <p class="<?php echo $lowercaseValid ? "valid" : "invalid"; ?>">
                    ● Lowercase
                </p>
                <p class="<?php echo $numberValid ? "valid" : "invalid"; ?>">
                    ● Number
                </p>
                <p class="<?php echo $symbolValid ? "valid" : "invalid"; ?>">
                    ● Symbols
                </p>
            </div>
        </div>
    <?php endif; ?>
</section>