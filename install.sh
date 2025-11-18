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

# Run setup
python3 setup.py
if [ $? -ne 0 ]; then
    echo ""
    echo "Setup failed. Please check the error messages above."
    exit 1
fi

echo ""
echo "========================================"
echo "Setup completed successfully!"
echo "========================================"
echo ""
echo "To start the application, run:"
echo "  python3 main.py"
echo ""
echo "If setup failed, try:"
echo "  python3 download_models.py"
echo ""