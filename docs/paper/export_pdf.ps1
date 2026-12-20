param(
    [string]$DocumentPath = (Join-Path $PSScriptRoot '../../build/artifacts/bao-cao-baseline-startup-food-app.docx')
)
$ErrorActionPreference = 'Stop'
$resolved = (Resolve-Path -LiteralPath $DocumentPath).Path
$pdfPath = [System.IO.Path]::ChangeExtension($resolved, '.pdf')
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($resolved, $false, $false)
    $document.Fields.Update() | Out-Null
    foreach ($toc in $document.TablesOfContents) { $toc.Update() }
    $document.Repaginate()
    $pages = $document.ComputeStatistics(2)
    $document.Save()
    $document.ExportAsFixedFormat($pdfPath, 17)
    Write-Output "Word pages: $pages"
    Write-Output "DOCX: $resolved"
    Write-Output "PDF: $pdfPath"
} finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($null -ne $word) { $word.Quit() }
}
