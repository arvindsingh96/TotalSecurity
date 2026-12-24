<section class="profile-container" aria-labelledby="profile-title">
    <div class="profile-intro">
        <h1 id="profile-title">Your Profile</h1>
        <p>View and manage your account details.</p>
    </div>

    <?php if ($profileError !== ""): ?>
        <p class="profile-message profile-message--error" role="alert">
            <?php echo htmlspecialchars($profileError, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <?php if ($profileSuccess !== ""): ?>
        <p class="profile-message profile-message--success" role="status">
            <?php echo htmlspecialchars($profileSuccess, ENT_QUOTES, "UTF-8"); ?>
        </p>
    <?php endif; ?>

    <?php if ($profileUser !== null): ?>
        <div class="profile-details">
            <h2>Account details</h2>
            <dl>
                <div>
                    <dt>Name</dt>
                    <dd><?php echo htmlspecialchars($profileUser["name"], ENT_QUOTES, "UTF-8"); ?></dd>
                </div>
                <div>
                    <dt>Email</dt>
                    <dd><?php echo htmlspecialchars($profileUser["email"], ENT_QUOTES, "UTF-8"); ?></dd>
                </div>
            </dl>
        </div>

        <section class="profile-section" aria-labelledby="change-email-title">
            <h2 id="change-email-title">Change email</h2>
            <form class="profile-form" method="POST" action="index.php?page=profile">
                <input type="hidden" name="csrf_token" value="<?php echo htmlspecialchars($profileCsrfToken, ENT_QUOTES, "UTF-8"); ?>">
                <input type="hidden" name="action" value="change_email">

                <label for="profile-email">New email address</label>
                <input type="email" id="profile-email" name="email" autocomplete="email" required>

                <label for="email-current-password">Current password</label>
                <input type="password" id="email-current-password" name="current_password" autocomplete="current-password" required>

                <button type="submit">Update email</button>
            </form>
        </section>

        <section class="profile-section" aria-labelledby="change-password-title">
            <h2 id="change-password-title">Change password</h2>
            <form class="profile-form" method="POST" action="index.php?page=profile">
                <input type="hidden" name="csrf_token" value="<?php echo htmlspecialchars($profileCsrfToken, ENT_QUOTES, "UTF-8"); ?>">
                <input type="hidden" name="action" value="change_password">

                <label for="password-current-password">Current password</label>
                <input type="password" id="password-current-password" name="current_password" autocomplete="current-password" required>

                <label for="new-password">New password</label>
                <input type="password" id="new-password" name="new_password" autocomplete="new-password" minlength="8" required>

                <label for="confirm-password">Re-type new password</label>
                <input type="password" id="confirm-password" name="confirm_password" autocomplete="new-password" minlength="8" required>

                <button type="submit">Update password</button>
            </form>
        </section>

        <section class="profile-section" aria-labelledby="delete-account-title">
            <h2 id="delete-account-title">Delete account</h2>
            <p>This permanently deletes your account and cannot be undone.</p>

            <form class="profile-form" method="POST" action="index.php?page=profile" onsubmit="return confirm('Are you sure you want to permanently delete your account?');">
                <input type="hidden" name="csrf_token" value="<?php echo htmlspecialchars($profileCsrfToken, ENT_QUOTES, "UTF-8"); ?>">
                <input type="hidden" name="action" value="delete_account">

                <button class="profile-delete-button" type="submit">Delete account</button>
            </form>
        </section>
    <?php endif; ?>
</section>