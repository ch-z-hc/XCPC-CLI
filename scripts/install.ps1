param(
    [string]$BinDir = (Join-Path $env:USERPROFILE '.local\bin'),
    [switch]$SkipVenv,
    [switch]$SkipPrintDeps
)

$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$VenvDir = Join-Path $RepoRoot '.venv'
$VenvPython = Join-Path $VenvDir 'Scripts\python.exe'

if (-not $SkipVenv) {
    if (-not (Test-Path $VenvPython)) {
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            & uv venv --python 3.13 $VenvDir
        } elseif (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv $VenvDir
        } else {
            & python -m venv $VenvDir
        }
    }

    $reqFiles = @((Join-Path $RepoRoot 'requirements.txt'))
    if (-not $SkipPrintDeps) {
        $reqFiles += (Join-Path $RepoRoot 'print\requirements.txt')
    }

    if (Get-Command uv -ErrorAction SilentlyContinue) {
        $uvArgs = @('pip', 'install', '--python', $VenvPython)
        foreach ($r in $reqFiles) { $uvArgs += @('-r', $r) }
        & uv @uvArgs
    } else {
        foreach ($r in $reqFiles) {
            & $VenvPython -m pip install -r $r
        }
    }
}

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null

# 1. Record repo root for printfile.exe
$rootFile = Join-Path $BinDir 'xcpc-cli.root'
[System.IO.File]::WriteAllText($rootFile, $RepoRoot, [System.Text.UTF8Encoding]::new($false))

# 2. Install submit.cmd shim
$submitShim = @"
@echo off
setlocal
set "XCPC_CLI_ROOT=$RepoRoot"
set "QOJ_SUBMIT_VENV=%XCPC_CLI_ROOT%\.venv"
"%QOJ_SUBMIT_VENV%\Scripts\python.exe" -X utf8 "%XCPC_CLI_ROOT%\submit" %*
exit /b %ERRORLEVEL%
"@
[System.IO.File]::WriteAllText((Join-Path $BinDir 'submit.cmd'), $submitShim, [System.Text.Encoding]::ASCII)

# 3. Compile native printfile.exe launcher
$csc = 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) {
    throw "Cannot find C# compiler at $csc"
}
$launcherSrc = Join-Path $RepoRoot 'print\Launcher.cs'
$launcherOut = Join-Path $BinDir 'printfile.exe'
& $csc /nologo /optimize+ "/out:$launcherOut" $launcherSrc
if ($LASTEXITCODE -ne 0) {
    throw "csc.exe failed with exit code $LASTEXITCODE"
}

Write-Output "Installed XCPC-CLI launchers into $BinDir -> $RepoRoot"
Write-Output "  submit:    $(Join-Path $BinDir 'submit.cmd')"
Write-Output "  printfile: $launcherOut"
Write-Output "Note: In PowerShell, keep 'function global:print { & `"`$env:USERPROFILE\.local\bin\printfile.exe`" @args }' in your profile to override Windows System32\print.exe."
