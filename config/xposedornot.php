
<?php

function checkEmailBreach($email)
{
    $email = urlencode($email);

    $url = "https://api.xposedornot.com/v1/check-email/" . $email;

    $response = @file_get_contents($url);

    if ($response == false) {
        return false;
    }

    $result = json_decode($response, true);


    return $result;
}

?>
