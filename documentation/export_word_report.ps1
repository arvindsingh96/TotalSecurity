param(
    [Parameter(Mandatory = $true)]
    [string]$DocumentPath,
    [Parameter(Mandatory = $true)]
    [string]$PdfPath
)

$ErrorActionPreference = "Stop"
$documentPath = (Resolve-Path -LiteralPath $DocumentPath).Path
$pdfDirectory = Split-Path -Parent $PdfPath
if (-not (Test-Path -LiteralPath $pdfDirectory)) {
    New-Item -ItemType Directory -Path $pdfDirectory | Out-Null
}
$word = $null
$document = $null

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.Options.UpdateFieldsAtPrint = $false
    $word.Options.UpdateLinksAtOpen = $false
    $document = $word.Documents.Open($documentPath, $false, $false, $false)

    for ($index = 1; $index -le $document.TablesOfContents.Count; $index++) {
        $tableOfContents = $document.TablesOfContents.Item($index)
        $tableOfContents.Update()
    }
    foreach ($section in $document.Sections) {
        [void]$section.Footers.Item(1).Range.Fields.Update()
    }
    $document.Repaginate()
    for ($index = 1; $index -le $document.TablesOfContents.Count; $index++) {
        $document.TablesOfContents.Item($index).UpdatePageNumbers()
    }
    $document.Save()
    $document.ExportAsFixedFormat((Join-Path $pdfDirectory (Split-Path -Leaf $PdfPath)), 17)

    Write-Output "Word report opened and saved. Pages: $($document.ComputeStatistics(2))"
    Write-Output "PDF exported to: $PdfPath"
} finally {
    if ($document) {
        $document.Close(0)
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($document)
    }
    if ($word) {
        $word.Quit()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    }
}
