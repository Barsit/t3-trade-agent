@echo off
echo === Testing T3 Trade Agent API ===
echo.

echo 1. Categories:
curl -s http://localhost:8000/api/categories

echo.
echo.
echo 2. Products (stainless steel):
curl -s "http://localhost:8000/api/products?keyword=stainless"

echo.
echo.
echo 3. Agent Chat (find pipes):
curl -s -X POST http://localhost:8000/api/agent/chat -H "Content-Type: application/json" -d "{"session_id":"demo","content":"Find me stainless steel pipes"}"

echo.
echo.
echo 4. T3 Sign:
curl -s -X POST http://localhost:8000/api/t3/sign -H "Content-Type: application/json" -d "{"name":"John Chen","email":"john@example.com"}"

echo.
echo.
echo 5. Inquiries:
curl -s http://localhost:8000/api/inquiries

echo.
echo.
pause
