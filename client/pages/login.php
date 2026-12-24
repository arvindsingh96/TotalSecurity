<section class="login-container" aria-labelledby="login-title">
    <div class="login-intro">
        <h1 id="login-title">Welcome back</h1>
        <p>Log in to your Total Security account.</p>
    </div>

    <?php if ($loginError !== ""): ?>
        <p class="login-message login-message--error" role="alert">
            <?php echo htmlspecialchars($loginError, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <?php if ($loginSuccess !== ""): ?>
        <p class="login-message login-message--success" role="status">
            <?php echo htmlspecialchars($loginSuccess, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <form class="login-form" method="POST" action="index.php?page=login">
        <div class="login-field">
            <label for="login-email">Email address</label>
            <input
                type="email"
                id="login-email"
                name="email"
                value="<?php echo htmlspecialchars($loginEmail, ENT_QUOTES, "UTF-8"); ?>"
                autocomplete="email"
                required>
        </div>

        <div class="login-field">
            <label for="login-password">Password</label>
            <input
                type="password"
                id="login-password"
                name="password"
                autocomplete="current-password"
                required>
        </div>

        <button type="submit">Login</button>
    </form>

    <p class="login-register-prompt">
        Don't have an account? <a href="index.php?page=register">Register</a>
    </p>
</section>
