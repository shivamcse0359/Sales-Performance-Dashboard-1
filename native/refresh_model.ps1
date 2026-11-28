$ErrorActionPreference = 'Stop'
$pkg = Join-Path $env:RUNNER_TEMP 'tabular-nuget'
nuget install Microsoft.AnalysisServices.retail.amd64 -Version 19.84.1 -OutputDirectory $pkg -ExcludeVersion -NonInteractive
if ($LASTEXITCODE) { throw 'TOM package installation failed' }
nuget install Microsoft.AnalysisServices.AdomdClient.retail.amd64 -Version 19.84.1 -OutputDirectory $pkg -ExcludeVersion -NonInteractive
if ($LASTEXITCODE) { throw 'ADOMD package installation failed' }
$core = Get-ChildItem $pkg -Filter Microsoft.AnalysisServices.Core.dll -Recurse | Where-Object { $_.FullName -notmatch 'netcore|netstandard' } | Select-Object -First 1
Add-Type -Path $core.FullName
Add-Type -Path (Join-Path $core.DirectoryName 'Microsoft.AnalysisServices.Tabular.dll')
$adomd = Get-ChildItem $pkg -Filter Microsoft.AnalysisServices.AdomdClient.dll -Recurse | Where-Object { $_.FullName -notmatch 'netcore|netstandard' } | Select-Object -First 1
Add-Type -Path $adomd.FullName
$serverProcess = Get-Process msmdsrv
$ports = Get-NetTCPConnection -State Listen | Where-Object { $_.OwningProcess -in $serverProcess.Id } | Select-Object -ExpandProperty LocalPort -Unique
if (!$ports) { throw 'Desktop Analysis Services listener missing' }
$found = $false
foreach ($port in $ports) {
    $server = New-Object Microsoft.AnalysisServices.Tabular.Server
    $server.Connect("Data Source=localhost:$port")
    try {
        foreach ($db in $server.Databases) {
            if (!$db.Model -or !$db.Model.Tables.Find('Fact Sales')) { continue }
            $db.Model.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
            $null = $db.Model.SaveChanges()
            $connection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port;Initial Catalog=$($db.ID)")
            $connection.Open()
            try {
                foreach ($file in Get-ChildItem native/queries/*.dax) {
                    $command = $connection.CreateCommand()
                    $command.CommandText = Get-Content $file.FullName -Raw
                    $reader = $command.ExecuteReader()
                    $rows = New-Object 'System.Collections.Generic.List[object]'
                    while ($reader.Read()) {
                        $record = [ordered]@{}
                        for ($index = 0; $index -lt $reader.FieldCount; $index++) {
                            $value = $reader.GetValue($index)
                            if ($value -is [System.DBNull]) { $value = '' }
                            $record[$reader.GetName($index)] = $value
                        }
                        $rows.Add([pscustomobject]$record)
                    }
                    $reader.Close()
                    $rows | Export-Csv -NoTypeInformation -Encoding UTF8 -Path (Join-Path 'reports' ($file.BaseName + '.csv'))
                    Write-Output "DAX evaluated $($file.Name) with $($rows.Count) rows"
                }
            } finally { $connection.Close() }
            $found = $true
        }
    } finally { $server.Disconnect() }
}
if (!$found) { throw 'MarginScope import model was not found' }
