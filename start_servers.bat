@echo off
echo Starting AI Job Tracker Application...
echo.

echo Starting Backend Server...
start "Backend" cmd /k "cd /d backend && python app.py"

echo Waiting 3 seconds for backend to start...
timeout /t 3 /nobreak > nul

echo Starting Frontend Server...
start "Frontend" cmd /k "cd /d frontend && npm start"

echo.
echo Both servers are starting...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:3000
echo.
pause