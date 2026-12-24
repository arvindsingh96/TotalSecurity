<section class="register-container">

    <div class="register-intro">
        <h1>Verify your email</h1>
        <p>Enter the 6-digit OTP sent to your email address.</p>
    </div>

    <?php if (isset($otpError) && $otpError != ""): ?>
        <p class="register-message register-message--error">
            <?php echo htmlspecialchars($otpError); ?>
        </p>
    <?php endif; ?>

    <form class="register-form" method="POST">

        <div class="register-field">
            <label for="otp">Enter OTP</label>
            <input
                type="text"
                id="otp"
                name="otp"
                maxlength="6"
                pattern="[0-9]{6}"
                required>
        </div>

        <button type="submit">Verify OTP</button>

    </form>

</section>