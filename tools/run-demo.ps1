param(
    [switch]$OpenBrowser
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$tools = Join-Path $root '.tools'
$logs = Join-Path $tools 'logs'
$temp = Join-Path $tools 'tmp'
New-Item -ItemType Directory -Force -Path $logs, $temp | Out-Null
$env:TEMP = $temp
$env:TMP = $temp

function Test-Listening([int]$Port) {
    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    return [bool]$connections
}

function Wait-Port([int]$Port, [int]$Seconds) {
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-Listening $Port) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Start-LocalService([string]$FilePath, [string[]]$ArgumentList, [string]$WorkingDirectory, [string]$OutLog, [string]$ErrLog) {
    $process = Start-Process -FilePath $FilePath -ArgumentList $ArgumentList -WorkingDirectory $WorkingDirectory `
        -RedirectStandardOutput $OutLog -RedirectStandardError $ErrLog -WindowStyle Hidden -PassThru
    return $process
}

# 1. Database (local verification MariaDB)
if (-not (Test-Listening 3307)) {
    $maria = Join-Path $tools 'mariadb\mariadb-10.11.6-winx64\bin\mariadbd.exe'
    $data = Join-Path $tools 'mariadb-data'
    if (-not (Test-Path $maria) -or -not (Test-Path $data)) {
        throw "Local MariaDB toolchain not found under $tools. Use the standard MySQL 8 setup in README.md instead."
    }
    Write-Host 'Starting MariaDB on 127.0.0.1:3307 ...'
    Start-LocalService -FilePath $maria -ArgumentList @("--datadir=$data", '--port=3307', '--bind-address=127.0.0.1', "--tmpdir=$temp", '--console', '--skip-name-resolve') `
        -WorkingDirectory $root -OutLog (Join-Path $logs 'mariadb.out.log') -ErrLog (Join-Path $logs 'mariadb.err.log') | Out-Null
    if (-not (Wait-Port 3307 30)) { throw 'MariaDB did not start on port 3307. See .tools\logs\mariadb.err.log.' }
} else {
    Write-Host 'MariaDB is already listening on 127.0.0.1:3307.'
}

# 2. Backend
if (-not (Test-Listening 8080)) {
    $java = Join-Path $tools 'jdk17\jdk-17.0.21.1+2\bin\java.exe'
    $jar = Join-Path $root 'backend\target\student-evaluation-1.0.0.jar'
    if (-not (Test-Path $java)) {
        throw "JDK 17 toolchain not found at $java. Use the standard setup in README.md instead."
    }
    if (-not (Test-Path $jar)) {
        Write-Host 'Backend jar not found; building it with Maven ...'
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build-backend.ps1') -Package
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path $jar)) { throw 'Backend package build failed.' }
    }
    $env:DB_URL = 'jdbc:mysql://127.0.0.1:3307/student_evaluation?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true'
    $env:DB_USERNAME = 'root'
    $env:DB_PASSWORD = 'root'
    Write-Host 'Starting Spring Boot backend on 127.0.0.1:8080 ...'
    Start-LocalService -FilePath $java -ArgumentList @('-jar', $jar) -WorkingDirectory (Join-Path $root 'backend') `
        -OutLog (Join-Path $logs 'backend.out.log') -ErrLog (Join-Path $logs 'backend.err.log') | Out-Null
    if (-not (Wait-Port 8080 60)) { throw 'Backend did not start on port 8080. See .tools\logs\backend.err.log.' }
} else {
    Write-Host 'Backend is already listening on 127.0.0.1:8080.'
}

# 3. Frontend (Vite dev server)
if (-not (Test-Listening 5173)) {
    $node = (Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source)
    if (-not $node) {
        $node = Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
    }
    $vite = Join-Path $root 'frontend\node_modules\vite\bin\vite.js'
    if (-not (Test-Path $node)) { throw 'Node.js was not found. Install Node 18+ or use the standard setup in README.md.' }
    if (-not (Test-Path $vite)) { throw 'Frontend dependencies are missing. Run "npm install" in frontend first.' }
    $nodeDir = Split-Path -Parent $node
    $env:PATH = "$nodeDir;$env:PATH"
    Write-Host 'Starting Vite frontend on 127.0.0.1:5173 ...'
    Start-LocalService -FilePath $node -ArgumentList @($vite, '--host', '127.0.0.1', '--port', '5173') -WorkingDirectory (Join-Path $root 'frontend') `
        -OutLog (Join-Path $logs 'frontend.out.log') -ErrLog (Join-Path $logs 'frontend.err.log') | Out-Null
    if (-not (Wait-Port 5173 60)) { throw 'Frontend did not start on port 5173. See .tools\logs\frontend.err.log.' }
} else {
    Write-Host 'Frontend is already listening on 127.0.0.1:5173.'
}

# 4. Confirm the API answers a real login
$loginOk = $false
for ($i = 0; $i -lt 20; $i++) {
    try {
        $body = @{ username = 'admin'; password = '123456' } | ConvertTo-Json
        $login = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/auth/login' -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 3
        if ($login.code -eq 200) { $loginOk = $true; break }
    } catch {
        Start-Sleep -Milliseconds 500
    }
}
if (-not $loginOk) { throw 'Backend is up but the demo login failed. Check .tools\logs\backend.err.log.' }

Write-Host ''
Write-Host 'Project is running.'
Write-Host '  Frontend : http://127.0.0.1:5173/#/login'
Write-Host '  API      : http://127.0.0.1:8080'
Write-Host '  Database : 127.0.0.1:3307 (local MariaDB test server)'
Write-Host '  Accounts : admin / advisor1 / rep1 / student1, password 123456'
Write-Host '  Logs     : .tools\logs\'

if ($OpenBrowser) {
    Start-Process 'http://127.0.0.1:5173/#/login'
}
