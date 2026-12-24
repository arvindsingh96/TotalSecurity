param(
    [Parameter(Mandatory = $true)]
    [string]$PresentationPath
)

$ErrorActionPreference = "Stop"
$path = (Resolve-Path -LiteralPath $PresentationPath).Path
$powerPoint = $null
$presentation = $null

try {
    $powerPoint = New-Object -ComObject PowerPoint.Application
    $presentation = $powerPoint.Presentations.Open($path, 0, 0, 0)

    foreach ($slide in $presentation.Slides) {
        $title = $slide.Shapes.Item("SlideTitle")
        $effect = $slide.TimeLine.MainSequence.AddEffect($title, 10, 0, 3)
        $effect.Timing.Duration = 0.6

        $transition = $slide.SlideShowTransition
        $transition.EntryEffect = 1793
        $transition.Speed = 2
        $transition.AdvanceOnClick = -1
    }

    $presentation.Save()
    Write-Output "Embedded PowerPoint fade animations and transitions on $($presentation.Slides.Count) slides."
} finally {
    if ($presentation) {
        $presentation.Close()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($presentation)
    }
    if ($powerPoint) {
        $powerPoint.Quit()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($powerPoint)
    }
}
