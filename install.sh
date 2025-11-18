#!/bin/bash

echo "========================================"
echo "ATS Resume Calculator - Linux/Mac Setup"
echo "========================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ first"
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "ERROR: Python $python_version detected. Requires Python 3.8+"
    exit 1
fi

echo "✅ Python $python_version detected"

# Upgrade pip and setuptools first to prevent build issues
echo "🔧 Upgrading pip and setuptools..."
python3 -m pip install --upgrade pip setuptools wheel
if [ $? -ne 0 ]; then
    echo "❌ Failed to upgrade pip/setuptools"
    exit 1
fi

# Install PyTorch with compatible version (not the outdated 2.1.0)
echo "🔧 Installing PyTorch (latest compatible version)..."
python3 -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
if [ $? -ne 0 ]; then
    echo "❌ PyTorch installation failed"
    exit 1
fi

# Run setup (will skip PyTorch since already installed)
python3 setup.py
if [ $? -ne 0 ]; then
    echo ""
    echo "Setup failed. Please check the error messages above."
    exit 1
fi

# Initialize database with proper schema
echo "🔧 Initializing database schema..."
python3 -c "
import sys
sys.path.append('.')
from app.database.db_manager import DatabaseManager
db = DatabaseManager()
print('✅ Database initialized with all required columns')
" 2>/dev/null || echo "⚠️ Database initialization skipped (will auto-create on first run)"

echo ""
echo "========================================"
echo "Setup completed successfully!"
echo "========================================"
echo ""
echo "📋 Next Steps:"
echo "1. Install Ollama for AI recommendations:"
echo "   curl -fsSL https://ollama.ai/install.sh | sh"
echo ""
echo "2. Pull the LLaMA model:"
echo "   ollama pull llama3.2:3b"
echo ""
echo "3. Start the application:"
echo "   python3 main.py"
echo ""
echo "🌐 Access URLs:"
echo "   Upload: http://127.0.0.1:8008/"
echo "   Screening: http://127.0.0.1:8008/screening"
echo ""
echo "If setup failed, try:"
echo "  python3 download_models.py"
echo ""