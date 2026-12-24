# Total Security

A PHP security toolkit with email breach checks, file hash and VirusTotal analysis, password generation and strength checking, user registration, login, profile management, and OTP verification.

## Requirements

- PHP 8.1 or newer
- PDO SQLite support
- PHP cURL extension
- XAMPP or another Apache/PHP environment

## Setup

1. Place the project in your web server document root.
2. Configure environment variables:

```text
VIRUSTOTAL_API_KEY=your-virustotal-api-key
SMTP_USERNAME=your-smtp-username
SMTP_PASSWORD=your-smtp-password-or-app-password
SMTP_FROM_ADDRESS=your-sender-email
```

For Apache/XAMPP, environment variables can be set in the virtual host or server configuration.

3. Initialize the SQLite database:

```text
php database/setup.php
```

4. Open `index.php` through your local web server.

## Security

Do not commit API keys, SMTP passwords, `.env` files, or the SQLite database. The `.gitignore` file excludes local database and environment files.
