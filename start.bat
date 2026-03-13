@echo off
echo =================================
echo    SignalOps AI Setup (Windows)
echo =================================
echo.

REM Backend Setup
echo Setting up backend...
cd backend

REM Check if venv exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -q -r requirements.txt

REM Check for .env
if not exist ".env" (
    echo WARNING: No .env file found!
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit backend\.env and add your API key!
    echo You need either:
    echo - ANTHROPIC_API_KEY (get from https://console.anthropic.com)
    echo - OPENAI_API_KEY (get from https://platform.openai.com)
    echo.
    pause
)

REM Initialize data
echo Initializing vector store...
python init_data.py

REM Start backend
echo Starting backend server...
start "SignalOps Backend" python main.py
cd ..

REM Frontend Setup
echo.
echo Setting up frontend...
cd frontend

REM Install dependencies if needed
if not exist "node_modules\" (
    echo Installing Node dependencies...
    call npm install
)

REM Start frontend
echo Starting frontend server...
start "SignalOps Frontend" npm run dev
cd ..

echo.
echo ========================================
echo    Setup complete!
echo ========================================
echo.
echo Frontend: http://localhost:3001
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C in each window to stop the servers
echo.
pause
