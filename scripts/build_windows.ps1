# Build portable Windows app (default: one file). Always without UPX.
# Usage:
#   .\scripts\build_windows.ps1               # onefile, version from VERSION
#   .\scripts\build_windows.ps1 -Onedir        # folder build
#   .\scripts\build_windows.ps1 -Version 0.2.1 # override version
#
param(
    [switch]$Onedir,
    [string]$Version
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

# --- Determine version -------------------------------------------------------
if ([string]::IsNullOrWhiteSpace($Version)) {
    $VersionFile = Join-Path $Root "VERSION"
    if (Test-Path $VersionFile) {
        $Version = Get-Content $VersionFile -Raw | Trim
    } else {
        $Version = "0.2.0"
        Write-Warning "VERSION file not found, using default $Version"
    }
}
if ([string]::IsNullOrWhiteSpace($Version)) { $Version = "0.2.0" }

$DistRoot = Join-Path $Root "releases"
$DistPath = Join-Path $DistRoot $Version
$Name = "Listorez2047"
$Entry = "src/listorez2047/__main__.py"
$Icon = "assets/icons/it.png"

# --- Pick Python -------------------------------------------------------------
if ($env:PYTHON) {
    $Python = $env:PYTHON
} elseif (Test-Path "C:\Program Files\Python313\python.exe") {
    $Python = "C:\Program Files\Python313\python.exe"
} elseif (Test-Path "C:\Program Files\Python312\python.exe") {
    $Python = "C:\Program Files\Python312\python.exe"
} else {
    $Python = "python"
}
Write-Host "Python: $Python"

# --- Check dependencies ------------------------------------------------------
$DepCheck = & $Python -c "import PyInstaller, PySide6, fitz, rapidocr_onnxruntime, onnxruntime" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing build dependencies..."
    & $Python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# --- Build -------------------------------------------------------------------
$Args = @(
    "--noconfirm",
    "--clean",
    "--windowed",
    "--name", $Name,
    "--paths", "src",
    "--add-data", "src/listorez2047/locales;listorez2047/locales",
    "--add-data", "src/listorez2047/appearance;listorez2047/appearance",
    "--add-data", "help;help",
    "--add-data", "assets/icons;assets/icons",
    "--collect-all", "rapidocr_onnxruntime",
    "--exclude-module", "surya",
    "--exclude-module", "transformers",
    "--exclude-module", "torch",
    "--exclude-module", "torchvision",
    "--noupx",
    "--distpath", $DistPath
)

if (-not $Onedir) {
    $Args += "--onefile"
}

if (Test-Path $Icon) {
    $Args += "--icon", $Icon
}

$Args += $Entry

Write-Host "Building Listorez2047 v$Version ..."
Write-Host "PyInstaller $($Args -join ' ')"
& $Python -m PyInstaller @Args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($Onedir) {
    Write-Host "Built portable folder: $DistPath\$Name\"
} else {
    Write-Host "Built portable file: $DistPath\$Name.exe"
}
Write-Host "Done."