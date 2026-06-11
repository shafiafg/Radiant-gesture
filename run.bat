@echo off
rem =========================================================================
rem   RADIANT HAND OVERLAY - Windows Desktop Launcher (Production-Grade)
rem =========================================================================
title Radiant Hand Overlay Launcher
setlocal EnableDelayedExpansion

cd /d "%~dp0"

echo =========================================================================
echo   __   __  ___  ___   ___   ___   _  _ _____   _   _   _ _  _ ___   ___ 
echo   \ \ / / ^| _ \^| _ \_ _^|   /_\ ^| \^| ^|_   _^| ^| ^| ^| ^| \^| ^|   \ \ / / 
echo    \ V /  ^|   /^| _^| _^|    / _ \^| .` ^| ^| ^|  ^| ^|_^| ^| .` ^| ^|) \ V /  
echo     \_/   ^|_^|_^\^|___^|___^|  /_/ \_\_\_^|_^| ^|_^|  ^|_____^|_^|\_^|___/ ^|_^|   
echo =========================================================================
echo  [SYSTEM INDUCTION LOG] Booting high-performance hardware CV overlay...
echo =========================================================================

set "SCRIPT_NAME=radiant_overlay.py"
set "MODE=%~1"

rem --- 1/3 VERIFY PYTHON PATH ---
echo [1/4] Verifying native python path allocations...
where python >nul 2>nul
if %errorlevel% neq 0 (
    goto :no_python
)

rem --- 2/4 VIRTUAL ENVIRONMENT MANAGERS ---
if not exist "venv\" (
    echo [2/4] Allocating isolated Python Virtual Environment (venv)...
    python -m venv venv
    if !errorlevel! neq 0 (
        goto :venv_failed
    )
) else (
    echo [2/4] Reusing cached isolated Virtual Environment (venv)...
)

echo [3/4] Registering isolated environment tokens...
call venv\Scripts\activate.bat
if !errorlevel! neq 0 (
    goto :venv_failed
)

rem --- 3/4 FETCH & UPGRADE VITAL COMPILER TOOLING (Non-blocking) ---
echo [4/4] Upgrading compiler vital installation packages (pip, setuptools, wheel)...
python -m pip install --upgrade pip setuptools wheel >nul 2>&1
if !errorlevel! neq 0 (
    echo [WARNING] Online pip core synchronization was interrupted by local network settings.
    echo           Proceeding with cached offline deployment models.
)

echo [DEBUG] Enforcing native camera tracking libraries (pygame, opencv-python, mediapipe, numpy)...
python -m pip install pygame opencv-python mediapipe numpy
if !errorlevel! neq 0 (
    goto :pip_failed
)

rem --- 4/4 LAUNCH TARGET MULTIPLEXER ---
echo.
echo =========================================================================
echo  [LAUNCH CONSOLE STATE] Dispatching runtime execution frames...
echo =========================================================================

if "%MODE%"=="terminal" goto :exec_term
if "%MODE%"=="t" goto :exec_term
if "%MODE%"=="build" goto :exec_build
if "%MODE%"=="b" goto :exec_build

:exec_default
echo [RUN] Launching default desktop graphical window...
python "%SCRIPT_NAME%"
if !errorlevel! neq 0 goto :app_failed
goto :end

:exec_term
echo [RUN] Launching high-verbosity terminal diagnostic frame...
python "%SCRIPT_NAME%" --terminal
if !errorlevel! neq 0 goto :app_failed
goto :end

:exec_build
echo [RUN] Synthesizing static compilation binary executable...
if exist "build.py" (
    python build.py
) else (
    echo [ERROR] No static custom build.py found inside the workspace context modules.
)
goto :end


rem --- ERROR STATES & ESCAPE ROUTINGS ---
:no_python
echo =========================================================================
echo   [CRITICAL SYSTEM FAULT] NATIVE PYTHON ENVIRONMENT MISSING OR CORRUPTED
echo =========================================================================
echo  We were unable to locate "python" in your Windows environmental PATH.
echo.
echo  TROUBLESHOOTING PATHWAYS:
echo    1. Download and install Python 3.10+ from https://www.python.org
echo    2. Remember to select "Add Python to PATH" during the installation setup window!
echo =========================================================================
pause
exit /b 1

:venv_failed
echo =========================================================================
echo   [CRITICAL SYSTEM FAULT] ISOLATED VIRTUAL WINDOW SUB-ALLOCATION FAILED
echo =========================================================================
echo  Could not create or hook into "venv" directory.
echo  Ensure you have read/write folder administrator permissions in this workspace.
echo =========================================================================
pause
exit /b 1

:pip_failed
echo =========================================================================
echo   [CRITICAL SYSTEM FAULT] COMPILING PLATFORM WHEELS/DEPENDENCIES FAILED
echo =========================================================================
echo  It appears an installation error occurred while compiling required packages.
echo.
echo  COMMON PATHWAYS TO ADAPT:
echo    1. [C++ WHEEL ERROR]: If the setup complained about "C++ Build Tools 14.0 or greater":
echo       - Install Microsoft C++ Build Tools from https://visualstudio.microsoft.com/visual-cpp-build-tools/
echo       - Or edit "%SCRIPT_NAME%" to catch the ImportError and mock/degrade missing modules.
echo.
echo    2. [VENV CORRUPTION]: If python flags are in bad status:
echo       - Delete the folder "venv" in this directory structure completely.
echo       - Execute "run.bat" again to build a clean set of dependencies.
echo =========================================================================
pause
exit /b 1

:app_failed
echo =========================================================================
echo   [CRITICAL ENGINE FAULT] RUNTIME ENCOUNTERED AN UNEXPECTED EXCEPTION
echo =========================================================================
echo  The Python application has crashed or exited on an invalid code execution path.
echo  Review stack backtraces printed above for debugging signals.
echo =========================================================================
pause
exit /b 1

:end
echo =========================================================================
echo   [SYSTEM TEARDOWN COMPLETE] Thank you for piloting Radiant Hand Overlay.
echo =========================================================================
exit /b 0
