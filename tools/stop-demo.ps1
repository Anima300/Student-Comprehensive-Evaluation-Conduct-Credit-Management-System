$ErrorActionPreference = 'Continue'

foreach ($port in 5173, 8080, 3307) {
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

Start-Sleep -Seconds 1
foreach ($port in 5173, 8080, 3307) {
    $stillUp = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($stillUp) { Write-Host "WARNING: port $port is still listening." }
    else { Write-Host "Port $port is closed." }
}
