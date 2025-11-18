"""
Standalone Model Downloader
Downloads all required models with robust error handling
"""
import subprocess
import sys
import os
from pathlib import Path

def download_spacy_model():
    """Download spaCy model with multiple attempts"""
    print("📥 Downloading spaCy en_core_web_sm model...")
    
    commands = [
        "python -m spacy download en_core_web_sm",
        "pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl"
    ]
    
    for i, cmd in enumerate(commands, 1):
        print(f"  Attempt {i}: {cmd}")
        try:
            result = subprocess.run(cmd, shell=True, check=True, timeout=300)
            print("  ✅ spaCy model downloaded successfully")
            return True
        except Exception as e:
            print(f"  ❌ Attempt {i} failed: {e}")
    
    print("❌ All spaCy download attempts failed")
    return False

def download_nltk_data():
    """Download NLTK data with SSL fixes"""
    print("📥 Downloading NLTK data...")
    
    try:
        import nltk
        import ssl
        
        # SSL certificate fix for corporate networks
        try:
            _create_unverified_https_context = ssl._create_unverified_context
        except AttributeError:
            pass
        else:
            ssl._create_default_https_context = _create_unverified_https_context
        
        # Download required datasets
        datasets = ['punkt', 'stopwords']
        for dataset in datasets:
            print(f"  Downloading {dataset}...")
            nltk.download(dataset, quiet=True)
            print(f"  ✅ {dataset} downloaded")
        
        return True
        
    except Exception as e:
        print(f"❌ NLTK download failed: {e}")
        return False

def download_sentence_transformer():
    """Download sentence transformer model"""
    print("📥 Downloading sentence transformer model...")
    
    try:
        from sentence_transformers import SentenceTransformer
        
        # Set cache directory
        cache_dir = Path("./models/sentence_transformers")
        cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(cache_dir)
        
        # Download model
        print("  Loading all-MiniLM-L6-v2...")
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("  ✅ Sentence transformer model ready")
        
        return True
        
    except Exception as e:
        print(f"❌ Sentence transformer download failed: {e}")
        return False

def verify_models():
    """Verify all models are working"""
    print("🔍 Verifying models...")
    
    # Test spaCy
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp("Test sentence")
        print("  ✅ spaCy model working")
        spacy_ok = True
    except Exception as e:
        print(f"  ❌ spaCy model failed: {e}")
        spacy_ok = False
    
    # Test NLTK
    try:
        import nltk
        nltk.data.find('tokenizers/punkt')
        nltk.data.find('corpora/stopwords')
        print("  ✅ NLTK data working")
        nltk_ok = True
    except Exception as e:
        print(f"  ❌ NLTK data failed: {e}")
        nltk_ok = False
    
    # Test sentence transformer
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        embeddings = model.encode(["test"])
        print("  ✅ Sentence transformer working")
        st_ok = True
    except Exception as e:
        print(f"  ❌ Sentence transformer failed: {e}")
        st_ok = False
    
    return spacy_ok and nltk_ok and st_ok

def main():
    """Download all models"""
    print("=" * 50)
    print("🤖 ATS Model Downloader")
    print("=" * 50)
    
    success = True
    
    # Download each model
    if not download_spacy_model():
        success = False
    
    if not download_nltk_data():
        success = False
    
    if not download_sentence_transformer():
        success = False
    
    # Verify everything works
    if success:
        if verify_models():
            print("\n🎉 All models downloaded and verified successfully!")
            return True
        else:
            print("\n❌ Model verification failed")
            return False
    else:
        print("\n❌ Some model downloads failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)