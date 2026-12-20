$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$tools = Join-Path $root '.tools'
$temp = Join-Path $tools 'tmp'
$frontend = Join-Path $root 'frontend'
$vite = Join-Path $frontend 'node_modules\vite\bin\vite.js'

$node = (Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source)
if (-not $node) {
    $node = Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
}

if (-not (Test-Path $node)) { throw 'Node.js was not found. Install Node 18+ or use the standard setup in README.md.' }
if (-not (Test-Path $vite)) { throw 'Frontend dependencies are missing. Run "npm install" in frontend first.' }

New-Item -ItemType Directory -Force -Path $temp | Out-Null
$env:PATH = "$(Split-Path -Parent $node);$env:PATH"
$env:TEMP = $temp
$env:TMP = $temp

Push-Location $frontend
$exitCode = 1
try {
    & $node $vite build
    $exitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $exitCode
