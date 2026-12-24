$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$tools = Join-Path $root '.tools'
$logs = Join-Path $tools 'logs'
$mysql = 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe'

if (-not (Test-Path $mysql)) {
    throw "MySQL client not found at $mysql. Use the standard MySQL 8 setup in README.md if this is another machine."
}

function Test-Listening([int]$Port) {
    return [bool](Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
}

function Wait-Port([int]$Port, [int]$Seconds) {
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-Listening $Port) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

# Start the project-local MySQL server when it is not already running. This lets the
# defense-day reset work even after "Project: Stop all services".
if (-not (Test-Listening 3306)) {
    $mysqlBase = 'C:\Program Files\MySQL\MySQL Server 8.4'
    $mysqld = Join-Path $mysqlBase 'bin\mysqld.exe'
    $data = Join-Path $tools 'mysql-data'
    if (-not (Test-Path $mysqld) -or -not (Test-Path $data)) {
        throw "Local MySQL 8.4 server or data directory not found. Expected $mysqld and $data."
    }
    New-Item -ItemType Directory -Force -Path $logs | Out-Null
    $mysqlIni = Join-Path $tools 'mysql.ini'
    @(
        '[mysqld]',
        "basedir=$mysqlBase",
        "datadir=$data",
        'port=3306',
        'bind-address=127.0.0.1',
        'mysqlx=0'
    ) | Set-Content -Path $mysqlIni -Encoding ASCII
    Write-Host 'Starting MySQL 8.4 on 127.0.0.1:3306 ...'
    Start-Process -FilePath $mysqld -ArgumentList @("--defaults-file=$mysqlIni", '--console') `
        -WorkingDirectory $root -RedirectStandardOutput (Join-Path $logs 'mysql.out.log') `
        -RedirectStandardError (Join-Path $logs 'mysql.err.log') -WindowStyle Hidden | Out-Null
    if (-not (Wait-Port 3306 60)) { throw 'MySQL did not start. See .tools\logs\mysql.err.log.' }
}

Write-Host 'Resetting demo data: 01_schema.sql -> 02_seed.sql -> 03_migration_review_workflow.sql'
$scripts = @(
    'sql\01_schema.sql',
    'sql\02_seed.sql',
    'sql\03_migration_review_workflow.sql'
)

$env:MYSQL_PWD = 'root'
foreach ($relative in $scripts) {
    $path = Join-Path $root $relative
    if (-not (Test-Path $path)) { throw "SQL script not found: $path" }
    $sqlPath = $path.Replace('\', '/')
    Write-Host "  running $relative"
    & $mysql --host=127.0.0.1 --port=3306 --user=root --default-character-set=utf8mb4 --execute="source $sqlPath"
    if ($LASTEXITCODE -ne 0) { throw "SQL script failed: $relative" }
}

$result = & $mysql --host=127.0.0.1 --port=3306 --user=root --default-character-set=utf8mb4 --database=student_evaluation --batch --skip-column-names --execute="SELECT CONCAT('users=', (SELECT COUNT(*) FROM sys_user), ' applications=', (SELECT COUNT(*) FROM bonus_application), ' results=', (SELECT COUNT(*) FROM student_term_result), ' transitions=', (SELECT COUNT(*) FROM term_status_transition));"
Write-Host "Seed check: $($result -join ' ')"
if ($result -notlike 'users=14 applications=12 results=8 transitions=12*') {
    throw "Unexpected seed counts: $result"
}

Write-Host ''
Write-Host 'Demo data was reset. Starting the app and opening the login page ...'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'run-demo.ps1') -OpenBrowser
if ($LASTEXITCODE -ne 0) { throw 'The database was reset, but starting the app failed. Check the task output and .tools\logs.' }
