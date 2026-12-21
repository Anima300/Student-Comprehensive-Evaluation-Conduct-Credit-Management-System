$ErrorActionPreference = 'Stop'
$host.ui.RawUI.WindowTitle = 'Spring Boot - Student Evaluation'
$root = Split-Path -Parent $PSScriptRoot
$java = Join-Path $root '.tools\jdk17\jdk-17.0.21.1+2\bin\java.exe'
$jar = Join-Path $root 'backend\target\student-evaluation-1.0.0.jar'

if (-not (Test-Path $java)) { throw "JDK 17 not found at $java." }
if (-not (Test-Path $jar)) { throw "Backend jar not found. Run the 'Backend: Package' task first." }
if (-not (Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue)) {
    throw 'MySQL is not running. Run the "Project: Run all services" task first.'
}
if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 8080 is already in use. Stop the existing backend first.'
}

$temp = Join-Path $root '.tools\tmp'
New-Item -ItemType Directory -Force -Path $temp | Out-Null
$env:TEMP = $temp
$env:TMP = $temp
$env:DB_URL = 'jdbc:mysql://127.0.0.1:3306/student_evaluation?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true'
$env:DB_USERNAME = 'root'
$env:DB_PASSWORD = 'root'
Write-Host 'Starting Spring Boot backend on http://127.0.0.1:8080 ...'
Set-Location (Join-Path $root 'backend')
& $java -jar $jar
