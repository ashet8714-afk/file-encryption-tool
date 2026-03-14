@echo off
echo Starting Web Encryption App...
cd /d "%~dp0"
echo.
echo ========================================
echo   File Encryption Web App
echo ========================================
echo.
echo Opening browser at http://127.0.0.1:5000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.
python app.py
pause

