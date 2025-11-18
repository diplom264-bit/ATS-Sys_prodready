@echo off
echo ========================================
echo ATS Resume Calculator - Windows Setup
echo ========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Upgrade pip and setuptools first to prevent build issues
echo 🔧 Upgrading pip and setuptools...
python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo ❌ Failed to upgrade pip/setuptools
    pause
    exit /b 1
)

REM Install PyTorch with compatible version (not the outdated 2.1.0)
echo 🔧 Installing PyTorch (latest compatible version)...
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 (
    echo ❌ PyTorch installation failed
    pause
    exit /b 1
)

REM Run setup (will skip PyTorch since already installed)
python setup.py
if errorlevel 1 (
    echo.
    echo Setup failed. Please check the error messages above.
    pause
    exit /b 1
)

REM Initialize database with proper schema
echo 🔧 Initializing database schema...
python -c "import sys; sys.path.append('.'); from app.database.db_manager import DatabaseManager; db = DatabaseManager(); print('✅ Database initialized with all required columns')" 2>nul || echo ⚠️ Database initialization skipped (will auto-create on first run)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo 📋 Next Steps:
echo 1. Install Ollama for AI recommendations:
echo    Download from: https://ollama.ai/download/windows
echo.
echo 2. Pull the LLaMA model:
echo    ollama pull llama3.2:3b
echo.
echo 3. Start the application:
echo    python main.py
echo.
echo 🌐 Access URLs:
echo    Upload: http://127.0.0.1:8008/
echo    Screening: http://127.0.0.1:8008/screening
echo.
echo If setup failed, try:
echo   python download_models.py
echo.
pause