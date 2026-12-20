$ErrorActionPreference = 'Continue'

foreach ($port in 5173, 8080, 3306, 3307) {
    $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    $listenerIds = @($connections | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($listenerIds.Count -eq 0) {
        Write-Host "Nothing listening on port $port."
        continue
    }
    foreach ($processId in $listenerIds) {
        Write-Host "Stopping process $processId on port $port ..."
        & taskkill.exe /PID $processId /T /F | Out-Null
    }
}

# MySQL can keep a monitor process alongside the listener. Stop every mysqld
# that belongs to this project's data directory or generated mysql.ini file.
$mysqlProcesses = @()
try {
    $mysqlProcesses = @(Get-CimInstance Win32_Process -Filter "Name='mysqld.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*final_week_project\.tools\mysql-data*' -or $_.CommandLine -like '*final_week_project\.tools\mysql.ini*' })
} catch {
    # The namespace may be unavailable in a restricted shell; the port kill above is the fallback.
}
foreach ($mysqlProcess in $mysqlProcesses) {
    Write-Host "Stopping MySQL process $($mysqlProcess.ProcessId) ..."
    & taskkill.exe /PID $mysqlProcess.ProcessId /T /F | Out-Null
}

Start-Sleep -Seconds 1
foreach ($port in 5173, 8080, 3306, 3307) {
    $stillUp = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($stillUp) { Write-Host "WARNING: port $port is still listening." }
    else { Write-Host "Port $port is closed." }
}
