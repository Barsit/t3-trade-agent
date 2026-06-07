@echo off
echo Starting T3 Trade Agent...
echo.

echo 1. Starting Backend (port 8000)...
cd /d "D:\code\shopping\t3-trade-agent\backend"
start "T3-Backend" cmd /c "python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
echo Backend starting...
timeout /t 4 /nobreak >nul

echo 2. Opening Frontend...
start http://localhost:8000

echo.
echo Backend running at http://localhost:8000
echo Frontend served by backend at the same URL
echo.
echo Try these API tests:
echo   curl http://localhost:8000/api/categories
echo   curl http://localhost:8000/api/products
echo.
pause
