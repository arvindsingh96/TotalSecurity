<?php

$password = "";




$length = isset($_POST["length"]) ? (int) $_POST["length"] : 12;

$uppercase = isset($_POST["uppercase"]);
$lowercase = isset($_POST["lowercase"]);
$numbers = isset($_POST["numbers"]);
$symbols = isset($_POST["symbols"]);

$characters = "";

if ($uppercase) {
    $characters .= "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
}

if ($lowercase) {
    $characters .= "abcdefghijklmnopqrstuvwxyz";
}

if ($numbers) {
    $characters .= "0123456789";
}

if ($symbols) {
    $characters .= "!@#$%^&*()_+-=[]{}|;:,.<>?";
}

if ($characters !== "" && $length > 0) {

    for ($i = 0; $i < $length; $i++) {
        // $var[randon_int(startindex ,lastindex)]
        $password .= $characters[random_int(0, strlen($characters) - 1)];
    }
}
?>

<section class="generator-container">

    <h1>Password Generator</h1>

    <div class="password-result">

        <h3>Generated Password</h3>

        <div class="password-output">
            <input
                type="text"
                id="generated-password"
                value="<?php echo htmlspecialchars($password); ?>"
                readonly>
        </div>

    </div>

    <form method="POST" data-login-required>

        <p class="requirements-label">Password requirements</p>

        <div class="requirements-options">
            <div class="length-option">
                <label for="length">Length</label>

                <input
                    type="number"
                    id="length"
                    name="length"
                    min="1"
                    value="<?php echo $length; ?>">
            </div>

            <label>
                <input
                    type="checkbox"
                    name="uppercase"
                    <?php echo $uppercase ? 'checked' : ''; ?>>
                Uppercase
            </label>

            <label>
                <input
                    type="checkbox"
                    name="lowercase"
                    <?php echo $lowercase ? 'checked' : ''; ?>>
                Lowercase
            </label>

            <label>
                <input
                    type="checkbox"
                    name="numbers"
                    <?php echo $numbers ? 'checked' : ''; ?>>
                Numbers
            </label>

            <label>
                <input
                    type="checkbox"
                    name="symbols"
                    <?php echo $symbols ? 'checked' : ''; ?>>
                Symbols
            </label>
        </div>

        <button type="submit">
            Generate Password
        </button>

    </form>

</section>