<?php
$currentPage = $_GET["page"] ?? "generator";
?>

<nav class="navbar">

    <a href="index.php?page=generator"
        class="navbar__link <?php echo ($currentPage == 'generator') ? 'navbar__link--active' : ''; ?>">
        Password Generator
    </a>

    <a href="index.php?page=strength"
        class="navbar__link <?php echo ($currentPage == 'strength') ? 'navbar__link--active' : ''; ?>">
        Password Strength
    </a>

    <a href="index.php?page=filechecker"
        class="navbar__link <?php echo ($currentPage == 'filechecker') ? 'navbar__link--active' : ''; ?>">
        File Checker
    </a>

    <a href="index.php?page=emailchecker"
        class="navbar__link <?php echo ($currentPage == 'emailchecker') ? 'navbar__link--active' : ''; ?>">
        Email Breach Checker
    </a>

</nav>