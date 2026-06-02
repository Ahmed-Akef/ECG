@echo off
echo Starting ECG Telemedicine Web Application...
echo Please wait while the server starts...

:: Start the Python Flask server in the background
start /b python app.py

:: Wait for 3 seconds to let the server fully start
timeout /t 3 /nobreak >nul

:: Open the website in the default web browser
start http://127.0.0.1:5000

echo Website opened! You can close this window when you are done.
pause
