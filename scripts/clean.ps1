# Remove build/test junk. Does not delete source, .venv, or user config.
# Usage (from repo root):  powershell -File scripts/clean.ps1
#
# What it removes:
#   build/, dist/, .pytest_cache/, .mypy_cache/, .ruff_cache/, htmlcov/, .tox/, .nox/, logs/
#   __pycache__/ directories (except inside .venv/ or venv/)
#   *.pyc, *.pyo, *.pyd, .coverage (except inside .venv/ or venv/)
#   *.egg-info directories
#   *.spec files (PyInstaller specs left in repo root)
#
# After removal it verifies that the junk is gone and reports the result.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "Cleaning $Root`n" -ForegroundColor Cyan

$Dirs = @(
    "build",
    "dist",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "htmlcov",
    ".tox",
    ".nox",
    "logs"
)

$RemovedDirs = New-Object System.Collections.Generic.List[string]
$RemovedFiles = New-Object System.Collections.Generic.List[string]

# --- Remove known junk directories ------------------------------------------
foreach ($d in $Dirs) {
    $p = Join-Path $Root $d
    if (Test-Path $p) {
        $size = (Get-ChildItem -Recurse -Force -Path $p -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
        Remove-Item -Recurse -Force $p -ErrorAction SilentlyContinue
        $RemovedDirs.Add("$d`t($size bytes)")
        Write-Host "removed $d" -ForegroundColor Green
    }
}

# --- Remove __pycache__ directories -----------------------------------------
$pycacheDirs = Get-ChildItem -Recurse -Force -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\.venv\\|\\venv\\" }
foreach ($d in $pycacheDirs) {
    $size = (Get-ChildItem -Recurse -Force -Path $d.FullName -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
    Remove-Item -Recurse -Force $d.FullName -ErrorAction SilentlyContinue
    $rel = $d.FullName.Substring($Root.Length).TrimStart("\")
    $RemovedDirs.Add("__pycache__`t($rel)`t($size bytes)")
    Write-Host "removed __pycache__ ($rel)" -ForegroundColor Green
}

# --- Remove compiled Python files -------------------------------------------
$pycFiles = Get-ChildItem -Recurse -Force -File -Include *.pyc,*.pyo,*.pyd,.coverage -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\.venv\\|\\venv\\" }
foreach ($f in $pycFiles) {
    Remove-Item -Force $f.FullName -ErrorAction SilentlyContinue
    $rel = $f.FullName.Substring($Root.Length).TrimStart("\")
    $RemovedFiles.Add($rel)
    Write-Host "removed $rel" -ForegroundColor Green
}

# --- Remove egg-info directories --------------------------------------------
$eggDirs = Get-ChildItem -Force -Directory -Filter "*.egg-info" -ErrorAction SilentlyContinue
foreach ($d in $eggDirs) {
    Remove-Item -Recurse -Force $d.FullName -ErrorAction SilentlyContinue
    $rel = $d.FullName.Substring($Root.Length).TrimStart("\")
    $RemovedDirs.Add("*.egg-info`t($rel)")
    Write-Host "removed $rel" -ForegroundColor Green
}

# --- Remove spec files ------------------------------------------------------
$specFiles = Get-ChildItem -Force -File -Filter "*.spec" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\.venv\\|\\venv\\" }
foreach ($f in $specFiles) {
    Remove-Item -Force $f.FullName -ErrorAction SilentlyContinue
    $rel = $f.FullName.Substring($Root.Length).TrimStart("\")
    $RemovedFiles.Add($rel)
    Write-Host "removed $rel" -ForegroundColor Green
}

Write-Host "`n--- Summary ---" -ForegroundColor Cyan
Write-Host "Directories removed: $($RemovedDirs.Count)"
Write-Host "Files removed:       $($RemovedFiles.Count)"
Write-Host ""

# --- Verify junk is gone ----------------------------------------------------
Write-Host "Verifying cleanup..." -ForegroundColor Cyan
$StillPresent = @()

foreach ($d in $Dirs) {
    $p = Join-Path $Root $d
    if (Test-Path $p) { $StillPresent += $d }
}

$remainingPycache = Get-ChildItem -Recurse -Force -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\.venv\\|\\venv\\" }
if ($remainingPycache) {
    $StillPresent += "__pycache__ (outside .venv/venv)"
}

$remainingSpecs = Get-ChildItem -Force -File -Filter "*.spec" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\.venv\\|\\venv\\" }
if ($remainingSpecs) {
    $StillPresent += "*.spec files"
}

if ($StillPresent.Count -eq 0) {
    Write-Host "Clean OK: no build/test junk remains." -ForegroundColor Green
} else {
    Write-Host "WARNING: the following items still exist:" -ForegroundColor Yellow
    $StillPresent | ForEach-Object { Write-Host "  - $_" -ForegroundColor Yellow }
    Write-Host "Clean completed with warnings." -ForegroundColor Yellow
}

Write-Host "`nClean done." -ForegroundColor Cyan