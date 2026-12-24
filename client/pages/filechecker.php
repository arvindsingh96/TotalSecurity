<?php

require_once __DIR__ . "/../../config/virustotal.php";

$filename = "";
$fileType = "";
$fileSize = "";
$hash = "";

$message = "";

$analysisStats = null;
$analysisResults = null;

if ($_SERVER["REQUEST_METHOD"] === "POST") {


    if (!empty($_POST["hash"])) {

        $hash = $_POST["hash"];
    } elseif (isset($_FILES["file"])) {

        $filename = $_FILES["file"]["name"];
        $temporaryFile = $_FILES["file"]["tmp_name"];

        // File type
        $fileType = $_FILES["file"]["type"];

        // File size in KB
        $fileSize = round($_FILES["file"]["size"] / 1024, 2);

        // Calculate SHA-256
        $hash = hash_file("sha256", $temporaryFile);
    }



    if ($hash !== "") {

        if ($virusTotalApiKey === "") {
            $message = "VirusTotal API key is not configured.";
        } else {

        // VirusTotal API URL
        $url = $virusTotalUrl . $hash;

        // cURL is a PHP function used to communicate with servers using HTTP and HTTPS.

        // curl_init is used to create a new HTTP request and use $url as the destination.
        $ch = curl_init($url);

        // curl_setopt is used to set an option/configuration for the request.
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);

        // CURLOPT_HTTPHEADER is used to send header information to the application.
        curl_setopt($ch, CURLOPT_HTTPHEADER, [

            // Send API key
            "x-apikey: " . $virusTotalApiKey,

            // Need response in JSON format
            "Accept: application/json"
        ]);

        $response = curl_exec($ch);

        curl_close($ch);


        // Convert JSON response into PHP array
        $virusTotalData = json_decode($response, true);

        // Get VirusTotal information
        if (isset($virusTotalData["data"]["attributes"])) {

            $attributes = $virusTotalData["data"]["attributes"];

            // ?? is used to check if value does not exist
            $analysisStats = $attributes["last_analysis_stats"] ?? null;

            $analysisResults = $attributes["last_analysis_results"] ?? null;

            $message = "VirusTotal report found.";
        } else {

            $message = "No VirusTotal report found for this file hash.";
        }
        }
    }
}

?>

<section class="filechecker-container">

    <h1>File Checker</h1>

    <p>
        Upload a file or enter a SHA-256 hash to check it with VirusTotal.
    </p>



    <!-- enctype tell we need to uplod a file  -->
    <form method="POST" enctype="multipart/form-data" data-login-required>

        <label for="file">
            Select File
        </label>

        <input
            type="file"
            id="file"
            name="file">

        <button type="submit">
            Check File
        </button>

    </form>


    <p>
        OR
    </p>




    <form method="POST" data-login-required>

        <label for="hash">
            Enter SHA-256 Hash
        </label>

        <input
            type="text"
            id="hash"
            name="hash"
            placeholder="Enter SHA-256 hash">

        <button type="submit">
            Check Hash
        </button>

    </form>


    <?php if ($message !== ""): ?>

        <p>
            <?php echo ($message); ?>
        </p>

    <?php endif; ?>


    <?php if ($hash !== ""): ?>

        <div class="file-result">

            <h2>File Security Report</h2>


            <?php if ($filename !== ""): ?>

                <p>
                    <strong>File Name:</strong>
                    <?php echo ($filename); ?>
                </p>

            <?php endif; ?>


            <?php if ($fileType !== ""): ?>

                <p>
                    <strong>File Type:</strong>
                    <?php echo ($fileType); ?>
                </p>

            <?php endif; ?>


            <?php if ($fileSize !== ""): ?>

                <p>
                    <strong>File Size:</strong>
                    <?php echo ($fileSize); ?> KB
                </p>

            <?php endif; ?>


            <p>
                <strong>SHA-256:</strong>
                <?php echo ($hash); ?>
            </p>


            <?php if ($analysisStats !== null): ?>

                <h3>VirusTotal Detection Summary</h3>

                <p>
                    <strong>Malicious:</strong>
                    <?php echo (int)($analysisStats["malicious"] ?? 0); ?>
                </p>

                <p>
                    <strong>Suspicious:</strong>
                    <?php echo (int)($analysisStats["suspicious"] ?? 0); ?>
                </p>

                <p>
                    <strong>Undetected:</strong>
                    <?php echo (int)($analysisStats["undetected"] ?? 0); ?>
                </p>

                <p>
                    <strong>Harmless:</strong>
                    <?php echo (int)($analysisStats["harmless"] ?? 0); ?>
                </p>


                <?php

                $maliciousCount = (int)($analysisStats["malicious"] ?? 0);
                $suspiciousCount = (int)($analysisStats["suspicious"] ?? 0);

                ?>

                <h3>Overall Result</h3>


                <?php if ($maliciousCount > 0): ?>

                    <p class="status-malicious">
                        Malicious detection found
                    </p>

                <?php elseif ($suspiciousCount > 0): ?>

                    <p class="status-suspicious">
                        Suspicious detection found
                    </p>

                <?php else: ?>

                    <p class="status-safe">
                        No malicious or suspicious detection reported
                    </p>

                <?php endif; ?>


                <?php if ($analysisResults !== null): ?>

                    <h3>Security Engine Results</h3>

                    <div class="vendor-results-grid">

                        <?php
                        // slice array  from 0 to 20 index
                        $engineResults = array_slice(
                            $analysisResults,
                            0,
                            20,
                            true
                        );
                        // chunk divide array after 10 rows
                        $engineTables = array_chunk(
                            $engineResults,
                            10,
                            true
                        );

                        foreach ($engineTables as $engineTable):
                        ?>

                            <table class="vendor-results">

                                <thead>
                                    <tr>
                                        <th>Security Engine</th>
                                        <th>Category</th>
                                        <th>Detection</th>
                                    </tr>
                                </thead>

                                <tbody>

                                    <?php foreach ($engineTable as $engineName => $result): ?>

                                        <tr>

                                            <td>
                                                <?php echo ($engineName); ?>
                                            </td>

                                            <td>
                                                <?php echo (
                                                    $result["category"] ?? "Unknown"
                                                ); ?>
                                            </td>

                                            <td>
                                                <?php echo (
                                                    $result["result"] ?? "No detection"
                                                ); ?>
                                            </td>

                                        </tr>

                                    <?php endforeach; ?>

                                </tbody>

                            </table>

                        <?php endforeach; ?>

                    </div>

                <?php endif; ?>

            <?php endif; ?>

        </div>

    <?php endif; ?>

</section>