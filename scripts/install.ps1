param(
    [string]$BinDir = (Join-Path $env:USERPROFILE '.local\bin'),
    [string]$Python,
    [switch]$SkipVenv,
    [switch]$SkipPrintDeps,
    [switch]$InstallBrowser
)

$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$VenvDir = Join-Path $RepoRoot '.venv'
$VenvPython = Join-Path $VenvDir 'Scripts\python.exe'

if (-not $SkipVenv) {
    if (-not (Test-Path $VenvPython)) {
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            if ($Python) {
                & uv venv --python $Python $VenvDir
            } else {
                & uv venv $VenvDir
            }
        } elseif ($Python) {
            & $Python -m venv $VenvDir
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

    if ($InstallBrowser -and -not $SkipPrintDeps) {
        & $VenvPython -m playwright install chromium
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

$userPathEntries = ([Environment]::GetEnvironmentVariable('Path', 'User') -split ';') | ForEach-Object { $_.TrimEnd('\') }
if ($userPathEntries -notcontains $BinDir.TrimEnd('\')) {
    Write-Output "Hint: Add '$BinDir' to your User Path to run submit / printfile from any directory."
}

if (-not $SkipPrintDeps -and (Test-Path $VenvPython)) {
    $chromiumCheck = & $VenvPython -c "import os; from playwright.sync_api import sync_playwright; p=sync_playwright().start(); path=p.chromium.executable_path; p.stop(); print('OK' if os.path.isfile(path) else path)" 2>$null
    if ($chromiumCheck -ne 'OK') {
        Write-Output "Hint: Playwright Chromium is not installed for this .venv yet. Run:"
        Write-Output "  `"$VenvPython`" -m playwright install chromium"
    }
}

Write-Output "Note: In PowerShell, keep 'function global:print { & `"`$env:USERPROFILE\.local\bin\printfile.exe`" @args }' in your profile to override Windows System32\print.exe."
