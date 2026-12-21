$ErrorActionPreference = 'Stop'
$host.ui.RawUI.WindowTitle = 'Vue + Element Plus - Vite'
$root = Split-Path -Parent $PSScriptRoot
$frontend = Join-Path $root 'frontend'
$vite = Join-Path $frontend 'node_modules\vite\bin\vite.js'
$node = (Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source)
if (-not $node) {
    $node = Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
}

if (-not (Test-Path $node)) { throw 'Node.js was not found. Install Node 18+ and run npm install in frontend.' }
if (-not (Test-Path $vite)) { throw 'Frontend dependencies are missing. Run "npm install" in frontend first.' }
if (Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 5173 is already in use. Stop the existing frontend first.'
}

$nodeDir = Split-Path -Parent $node
$temp = Join-Path $root '.tools\tmp'
New-Item -ItemType Directory -Force -Path $temp | Out-Null
$env:PATH = "$nodeDir;$env:PATH"
$env:TEMP = $temp
$env:TMP = $temp
Write-Host 'Starting Vue 3 + Element Plus on http://127.0.0.1:5173 ...'
Set-Location $frontend
& $node $vite --host 127.0.0.1 --port 5173
