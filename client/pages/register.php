<section class="register-container" aria-labelledby="register-title">
    <div class="register-intro">
        <h1 id="register-title">Create your account</h1>
        <p>Register to use the Total Security tools.</p>
    </div>

    <?php if ($registrationError !== ""): ?>
        <p class="register-message register-message--error" role="alert">
            <?php echo htmlspecialchars($registrationError, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <form class="register-form" method="POST" action="index.php?page=register">
        <input
            type="hidden"
            name="csrf_token"
            value="<?php echo htmlspecialchars($registrationCsrfToken, ENT_QUOTES, "UTF-8"); ?>">

        <div class="register-field">
            <label for="register-name">Name</label>
            <input
                type="text"
                id="register-name"
                name="name"
                value="<?php echo htmlspecialchars($name, ENT_QUOTES, "UTF-8"); ?>"
                autocomplete="name"
                required>
        </div>

        <div class="register-field">
            <label for="register-email">Email address</label>
            <input
                type="email"
                id="register-email"
                name="email"
                value="<?php echo htmlspecialchars($email, ENT_QUOTES, "UTF-8"); ?>"
                autocomplete="email"
                required>
        </div>

        <div class="register-field">
            <label for="register-password">Password</label>
            <input
                type="password"
                id="register-password"
                name="password"
                minlength="8"
                autocomplete="new-password"
                required>
        </div>

        <div class="register-field">
            <label for="register-confirm-password">Confirm password</label>
            <input
                type="password"
                id="register-confirm-password"
                name="confirm_password"
                minlength="8"
                autocomplete="new-password"
                required>
        </div>

        <button type="submit">Register</button>
    </form>

    <p class="login-register-prompt">
        Already have an account? <a href="index.php?page=login">Login</a>
    </p>
</section>
