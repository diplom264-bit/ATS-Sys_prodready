# 🚀 Quick Start Guide

## One-Command Setup

### Windows
```cmd
install.bat
```

### Linux/Mac
```bash
chmod +x install.sh && ./install.sh
```

### Manual (All Platforms)
```bash
python setup.py
```

## Start Application
```bash
python main.py
```

## Access Points
- **Upload**: http://127.0.0.1:8008/
- **API Docs**: http://127.0.0.1:8008/docs

## Requirements
- Python 3.8+
- 4GB RAM
- Internet (for initial setup only)

## Troubleshooting

### Common Issues
1. **Python not found**: Install Python 3.8+ from python.org
2. **Pip errors**: Run `python -m pip install --upgrade pip`
3. **Model download fails**: Check internet connection
4. **Port 8008 busy**: Change port in main.py

### Verification
```bash
python -c "import torch, spacy, sentence_transformers; print('✅ All dependencies working')"
```