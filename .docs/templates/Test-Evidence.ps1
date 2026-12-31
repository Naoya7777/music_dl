# PowerShell 7.4+ で同一案件の初版から順に全改訂を渡す。
param([Parameter(Mandatory)][string[]]$Path)
$ErrorActionPreference = 'Stop'
$seen = @{}
foreach ($file in $Path) {
    $raw = Get-Content -LiteralPath $file -Raw -Encoding utf8
    if (!(Test-Json -Json $raw -SchemaFile "$PSScriptRoot/Evidence.schema.json")) { throw 'schema' }
    $e = $raw | ConvertFrom-Json -AsHashtable
    if ($e.revision -ne [long]$e.revision) { throw "revision" }
    $id = '{0}-r{1:D2}' -f $e.task_id, [long]$e.revision
    if ($e.report_id -cne $id -or [IO.Path]::GetFileName($file) -cne "$id.json" -or $seen.ContainsKey($id)) { throw 'report_id' }
    if ($e.revision -gt 1) {
        $prev = '{0}-r{1:D2}' -f $e.task_id, ([long]$e.revision - 1)
        if ($e.previous_report_id -cne $prev -or $seen[$prev] -cne $e.project_id) { throw 'previous_report_id' }
    }
    if ([DateTimeOffset]$e.timestamp_utc -ne [DateTimeOffset]$e.timestamp_jst) { throw 'timestamp' }
    $t = $e.test_results
    if ($t.existing + $t.added -ne $t.passed + $t.failed + $t.skipped) { throw 'test totals' }
    $seen[$id] = $e.project_id
    "PASS $id"
}
