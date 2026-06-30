@echo off
echo Starting No-Show Prediction System...

echo Starting Backend Server...
start cmd /k "cd backend && python train.py && python app.py"

echo Starting Frontend Server...
start cmd /k "cd frontend && npm install && npm run dev"

echo Both servers are starting up! Leave these windows open.
pause
