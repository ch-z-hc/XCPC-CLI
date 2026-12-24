@echo off
setlocal
set "XCPC_CLI_ROOT=%~dp0"
if "%XCPC_CLI_ROOT:~-1%"=="\" set "XCPC_CLI_ROOT=%XCPC_CLI_ROOT:~0,-1%"
if exist "%XCPC_CLI_ROOT%\.venv\Scripts\python.exe" (
    set "QOJ_SUBMIT_VENV=%XCPC_CLI_ROOT%\.venv"
    "%XCPC_CLI_ROOT%\.venv\Scripts\python.exe" -X utf8 "%XCPC_CLI_ROOT%\submit" %*
) else (
    py -3 -X utf8 "%XCPC_CLI_ROOT%\submit" %*
)
exit /b %ERRORLEVEL%
