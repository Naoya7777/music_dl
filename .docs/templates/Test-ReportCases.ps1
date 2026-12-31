# PowerShell 7.4+。実際のEvidenceから使い捨ての反例を作る。
param([Parameter(Mandatory)][string]$Evidence)
$ErrorActionPreference = 'Stop'
$check = Join-Path $PSScriptRoot 'Test-Evidence.ps1'
$sample = Get-Content -LiteralPath $Evidence -Raw -Encoding utf8
$folder = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
function Test-ReportCase([string]$Name, [scriptblock]$Change, [bool]$Expected = $false) {
    $a = $sample | ConvertFrom-Json -AsHashtable
    $b = $sample | ConvertFrom-Json -AsHashtable
    $b.revision = 2
    $b.previous_report_id = $a.report_id
    $b.report_id = "$($a.task_id)-r02"
    $first = Join-Path $folder "$($a.report_id).json"
    $second = Join-Path $folder "$($b.report_id).json"
    $paths = @($first,$second)
    . $Change
    $a | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $first -Encoding utf8NoBOM
    $b | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $second -Encoding utf8NoBOM
    $accepted = $true
    try { $null = & $check -Path $paths } catch { $accepted = $false }
    if ($Expected -ne $accepted) { throw "Unexpected result in $Name" }
    "PASS $Name"
}
try {
    $null = & $check -Path @($Evidence)
    Test-ReportCase revisionChain {} $true
    Test-ReportCase missing { $a.Remove('run_id') }
    Test-ReportCase wrongType { $a.test_results.added = '1' }
    Test-ReportCase negative { $a.test_results.passed = -1 }
    Test-ReportCase badSha { $a.tested_tree = 'bad' }
    Test-ReportCase duplicate { $paths = @($first,$first) }
    Test-ReportCase revision { $b.revision = 3 }
    Test-ReportCase missingParent { $paths = @($second) }
    Test-ReportCase previousId { $b.previous_report_id = $b.report_id }
    Test-ReportCase timestamp { $a.timestamp_jst = '2000-01-01T09:00:00+09:00' }
    Test-ReportCase missingDate {
        $a.timestamp_utc = '01:00Z'
        $a.timestamp_jst = '10:00+09:00'
    }
    Test-ReportCase totals { $a.test_results.passed++ }
    Test-ReportCase unknownField { $a['unexpected'] = 'synthetic' }
} finally {
    foreach ($file in Get-ChildItem -LiteralPath $folder -File -Filter '*.json') {
        Remove-Item -LiteralPath $file.FullName
    }
    Remove-Item -LiteralPath $folder.FullName
}
