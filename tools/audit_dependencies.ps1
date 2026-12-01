param(
    [Parameter(Mandatory)]
    [string]$AuditDirectory,
    [string]$BootstrapPython = 'python'
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$auditRoot = [System.IO.Path]::GetFullPath($AuditDirectory)
if (Test-Path -LiteralPath $auditRoot) {
    throw 'Use a new directory for the isolated dependency audit.'
}
& $BootstrapPython -m venv $auditRoot
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$auditPython = Join-Path $auditRoot 'Scripts/python.exe'

# Audit the current installer and the exact build requirements as well.
& $auditPython -m pip install --disable-pip-version-check --upgrade pip
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$buildRequirements = & $auditPython -c 'import sys,tomllib; print(*tomllib.load(open(sys.argv[1],"rb"))["build-system"]["requires"], sep=chr(10))' (Join-Path $projectRoot 'pyproject.toml')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (-not $buildRequirements) { throw 'Missing build requirements.' }
& $auditPython -m pip install --disable-pip-version-check @buildRequirements "$projectRoot[native,qa]"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $auditPython -m pip check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# The published third-party environment is already fully resolved. Only the
# unpublished local distribution is excluded. Keep bootstrap tooling in scope.
$packages = & $auditPython -m pip freeze --all --exclude zelio-engineering-skills
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (-not $packages -or @($packages | Where-Object {
    $_ -notmatch '^[A-Za-z0-9_.-]+==[^\s]+$' -or
    $_ -match '^zelio[-_.]engineering[-_.]skills=='
}).Count -gt 0) {
    throw 'Expected a nonempty snapshot of pinned third-party distributions only.'
}

$inventory = Join-Path $auditRoot 'third-party-requirements.txt'
$packages | Set-Content -LiteralPath $inventory -Encoding utf8
Write-Output "Auditing $(@($packages).Count) resolved third-party packages."
& $auditPython -m pip_audit --strict --no-deps --disable-pip --requirement $inventory
exit $LASTEXITCODE
