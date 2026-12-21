$ErrorActionPreference = 'Stop'
$workbench = 'C:\Program Files\MySQL\MySQL Workbench 8.0 CE\MySQLWorkbench.exe'
if (-not (Test-Path $workbench)) {
    throw "MySQL Workbench 8.0 CE was not found at $workbench. Install it from https://dev.mysql.com/downloads/workbench/."
}
Start-Process -FilePath $workbench
Write-Host 'MySQL Workbench opened. Use host 127.0.0.1, port 3306, user root, password root, schema student_evaluation.'
