param(
    [switch]$Package
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$tools = Join-Path $root '.tools'
$jdk = Join-Path $tools 'jdk17\jdk-17.0.21.1+2'
$mvn = Join-Path $tools 'apache-maven-3.9.9\bin\mvn.cmd'
$m2 = Join-Path $tools 'm2repo'

if (-not (Test-Path $jdk)) {
    throw "JDK 17 toolchain not found at $jdk. Use the standard setup in README.md instead."
}
if (-not (Test-Path $mvn)) {
    throw "Maven toolchain not found at $mvn. Use the standard setup in README.md instead."
}

$env:JAVA_HOME = $jdk
$goal = 'compile'
if ($Package) { $goal = 'package' }

Push-Location (Join-Path $root 'backend')
$exitCode = 1
try {
    & $mvn -q -DskipTests $goal "-Dmaven.repo.local=$m2"
    $exitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $exitCode
