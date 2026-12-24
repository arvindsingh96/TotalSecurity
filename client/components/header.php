<header class="ts-header">
    <div class="ts-header__inner">
        <div class="ts-header__brand">
            <div class="ts-header__logo">
                <span class="ts-header__logo-frame">
                    <img src="images/logo.svg" alt="Total Security">
                </span>
            </div>

            <div class="ts-header__title">
                <h1>Total Security</h1>
                <span class="ts-header__tagline">Security analysis platform</span>
            </div>
        </div>

        <div class="ts-header__account">
            <svg class="ts-header__account-icon" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm0 2c-4.42 0-8 2.24-8 5v1h16v-1c0-2.76-3.58-5-8-5Z" />
            </svg>
            <?php if (isset($_SESSION["user_id"])): ?>
                <a href="index.php?page=profile">
                    <?php echo htmlspecialchars($_SESSION["user_name"] ?? "Profile", ENT_QUOTES, "UTF-8"); ?>
                </a>
            <?php else: ?>
                <a href="index.php?page=register">Register</a>
                <span class="ts-header__account-divider" aria-hidden="true"></span>
                <a href="index.php?page=login">Login</a>
            <?php endif; ?>
        </div>
    </div>

    <?php include __DIR__ . "/navbar.php"; ?>
</header>
