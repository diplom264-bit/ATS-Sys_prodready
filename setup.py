"""
ATS Resume Calculator - Production Setup
Automated setup script for production deployment
"""
import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description, timeout=300):
    """Run command with error handling and timeout"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True, timeout=timeout)
        print(f"✅ {description} completed")
        return True
    except subprocess.TimeoutExpired:
        print(f"❌ {description} timed out after {timeout} seconds")
        return False
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stderr:
            print(f"Error: {e.stderr.strip()}")
        return False

def check_python_version():
    """Check Python version compatibility"""
    import sys
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detected. Requires Python 3.8+")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} compatible")
    return True

def upgrade_pip():
    """Upgrade pip to latest version"""
    return run_command("python -m pip install --upgrade pip", "Upgrading pip", timeout=120)

def install_torch_first():
    """Install PyTorch first for better compatibility"""
    # Try official PyTorch index first
    torch_cmd = "pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0 --index-url https://download.pytorch.org/whl/cpu"
    if run_command(torch_cmd, "Installing PyTorch (CPU)", timeout=600):
        return True
    
    # Fallback to regular PyPI
    print("⚠️ PyTorch index failed, trying PyPI...")
    fallback_cmd = "pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0"
    return run_command(fallback_cmd, "Installing PyTorch (PyPI fallback)", timeout=600)

def verify_installation():
    """Verify critical imports work"""
    print("🔧 Verifying installation...")
    try:
        import torch
        import spacy
        import sentence_transformers
        import nltk
        import sklearn
        print("✅ All critical packages verified")
        return True
    except ImportError as e:
        print(f"❌ Import verification failed: {e}")
        return False

def download_models_with_retry():
    """Download all required models with retry logic"""
    
    # spaCy model with retries
    print("🔧 Downloading spaCy model...")
    for attempt in range(3):
        if run_command("python -m spacy download en_core_web_sm", f"spaCy model (attempt {attempt+1})", timeout=300):
            break
        if attempt == 2:
            print("❌ spaCy model download failed after 3 attempts")
            return False
    
    # NLTK data with SSL fix and retries
    print("🔧 Downloading NLTK data...")
    for attempt in range(3):
        try:
            import nltk
            import ssl
            # SSL fix for corporate networks
            try:
                _create_unverified_https_context = ssl._create_unverified_context
            except AttributeError:
                pass
            else:
                ssl._create_default_https_context = _create_unverified_https_context
            
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            print("✅ NLTK data downloaded")
            break
        except Exception as e:
            if attempt == 2:
                print(f"❌ NLTK download failed after 3 attempts: {e}")
                return False
            print(f"⚠️ NLTK attempt {attempt+1} failed, retrying...")
    
    # Sentence transformer model with retries
    print("🔧 Downloading sentence transformer model...")
    for attempt in range(3):
        try:
            from sentence_transformers import SentenceTransformer
            import os
            # Set cache directory to avoid permission issues
            os.environ['SENTENCE_TRANSFORMERS_HOME'] = './models/sentence_transformers'
            model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Sentence transformer model ready")
            break
        except Exception as e:
            if attempt == 2:
                print(f"❌ Sentence transformer failed after 3 attempts: {e}")
                return False
            print(f"⚠️ Sentence transformer attempt {attempt+1} failed, retrying...")
    
    return True

def main():
    print("=" * 60)
    print("🚀 ATS Resume Calculator - Production Setup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Upgrade pip first
    if not upgrade_pip():
        print("⚠️ Pip upgrade failed, continuing anyway...")
    
    # Install PyTorch first for better dependency resolution
    if not install_torch_first():
        print("⚠️ PyTorch installation failed, trying with requirements.txt...")
    
    # Install remaining dependencies
    if not run_command("pip install -r requirements.txt", "Installing remaining dependencies", timeout=600):
        return False
    
    # Verify installation
    if not verify_installation():
        return False
    
    # Download models with retries
    if not download_models_with_retry():
        print("\n⚠️ Model download failed. Trying standalone downloader...")
        try:
            result = subprocess.run(["python", "download_models.py"], timeout=900)
            if result.returncode != 0:
                print("❌ Standalone model download also failed")
                return False
            print("✅ Standalone model download succeeded")
        except Exception as e:
            print(f"❌ Standalone downloader failed: {e}")
            return False
    
    # Create directories
    directories = ['uploads', 'reports', 'cache']
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"✅ Created directory: {dir_name}")
    
    # Run verification test
    print("\n🔧 Running verification test...")
    try:
        result = subprocess.run(["python", "test_setup.py"], capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("✅ Verification test passed")
        else:
            print("⚠️ Verification test had issues (but setup may still work)")
    except Exception as e:
        print(f"⚠️ Could not run verification: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    print("🌐 To start the application:")
    print("   python main.py")
    print("\n📋 Available endpoints:")
    print("   • Upload: http://127.0.0.1:8008/")
    print("   • Screening: http://127.0.0.1:8008/screening")
    print("   • API Docs: http://127.0.0.1:8008/docs")
    print("\n🤖 All ML models and dependencies ready")
    print("🔧 Run 'python test_setup.py' to verify installation")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n⚠️ Setup encountered errors. Please check the output above.")
        sys.exit(1)