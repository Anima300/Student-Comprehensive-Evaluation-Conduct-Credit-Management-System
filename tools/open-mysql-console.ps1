$ErrorActionPreference = 'Stop'
$mysql = 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe'

if (-not (Test-Path $mysql)) {
    throw "MySQL client not found at $mysql."
}
$connections = Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue
if (-not $connections) {
    throw 'MySQL is not running. Run the "Project: Run all services" task first.'
}

$env:MYSQL_PWD = 'root'
Write-Host 'Tables in student_evaluation:'
& $mysql --host=127.0.0.1 --port=3306 --user=root --database=student_evaluation --table --execute='SHOW TABLES;'
Write-Host ''
Write-Host 'Entering MySQL shell. Type SQL and press Enter; type quit to leave.'
& $mysql --host=127.0.0.1 --port=3306 --user=root --database=student_evaluation
