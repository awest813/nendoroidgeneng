@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  Nendoroid Generation (PSP / ULJS-00441) English Patcher
echo ============================================================
echo.
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed or not in PATH.
    pause
    exit /b 1
)
if not exist "Nendoroid Generation (Japan).iso" (
    echo [ERROR] Please place "Nendoroid Generation (Japan).iso" in this folder first.
    pause
    exit /b 1
)
echo [1/3] Validating translation text...
python en_patch\tools\validate_text.py
if errorlevel 1 (
    echo [ERROR] Text validation failed.
    pause
    exit /b 1
)
echo.
echo [2/3] Generating localized visual assets and building patched ISO...
python en_patch\build_patch.py
if errorlevel 1 (
    echo [ERROR] Build failed. Make sure Pillow and NumPy are installed: pip install -r requirements.txt
    pause
    exit /b 1
)
echo.
echo [3/3] Verifying patched ISO integrity...
python en_patch\tools\full_test_suite.py
if errorlevel 1 (
    echo [ERROR] ISO verification failed.
    pause
    exit /b 1
)
echo.
echo [SUCCESS] Built "Nendoroid Generation (Japan) [EN].iso"!
echo Reminder: Do NOT use in-game Data Install.
pause
