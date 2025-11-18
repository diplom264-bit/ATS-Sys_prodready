"""
Test Setup Verification
Quick test to verify all components work after setup
"""
import sys
from pathlib import Path

def test_python_version():
    """Test Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} (requires 3.8+)")
        return False

def test_core_imports():
    """Test core package imports"""
    packages = [
        ('fastapi', 'FastAPI web framework'),
        ('uvicorn', 'ASGI server'),
        ('fitz', 'PyMuPDF document processing'),
        ('docx', 'python-docx Word processing'),
        ('requests', 'HTTP library'),
        ('numpy', 'Numerical computing'),
        ('pandas', 'Data analysis'),
        ('sklearn', 'Machine learning')
    ]
    
    results = []
    for package, desc in packages:
        try:
            __import__(package)
            print(f"✅ {package} - {desc}")
            results.append(True)
        except ImportError:
            print(f"❌ {package} - {desc}")
            results.append(False)
    
    return all(results)

def test_ml_imports():
    """Test ML package imports"""
    ml_packages = [
        ('torch', 'PyTorch deep learning'),
        ('spacy', 'Natural language processing'),
        ('sentence_transformers', 'Sentence embeddings'),
        ('nltk', 'Natural language toolkit'),
        ('transformers', 'Hugging Face transformers')
    ]
    
    results = []
    for package, desc in ml_packages:
        try:
            __import__(package)
            print(f"✅ {package} - {desc}")
            results.append(True)
        except ImportError:
            print(f"❌ {package} - {desc}")
            results.append(False)
    
    return all(results)

def test_models():
    """Test model availability"""
    print("🧪 Testing models...")
    
    # Test spaCy model
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✅ spaCy en_core_web_sm model")
        spacy_ok = True
    except Exception as e:
        print(f"❌ spaCy model: {e}")
        spacy_ok = False
    
    # Test sentence transformer
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Sentence transformer all-MiniLM-L6-v2")
        st_ok = True
    except Exception as e:
        print(f"❌ Sentence transformer: {e}")
        st_ok = False
    
    # Test NLTK data
    try:
        import nltk
        nltk.data.find('tokenizers/punkt')
        nltk.data.find('corpora/stopwords')
        print("✅ NLTK punkt and stopwords")
        nltk_ok = True
    except Exception as e:
        print(f"❌ NLTK data: {e}")
        nltk_ok = False
    
    return spacy_ok and st_ok and nltk_ok

def test_app_components():
    """Test application components"""
    print("🧪 Testing app components...")
    
    try:
        from app.services.ml_enhanced_analyzer import MLEnhancedAnalyzer
        analyzer = MLEnhancedAnalyzer()
        print("✅ ML Enhanced Analyzer")
        
        from app.database.db_manager import DatabaseManager
        db = DatabaseManager()
        print("✅ Database Manager")
        
        from enhanced_skill_extractor import EnhancedSkillExtractor
        extractor = EnhancedSkillExtractor()
        print("✅ Enhanced Skill Extractor")
        
        return True
        
    except Exception as e:
        print(f"❌ App components: {e}")
        return False

def test_knowledge_base():
    """Test knowledge base"""
    print("🧪 Testing knowledge base...")
    
    try:
        kb_path = Path("knowledge_base/kb/knowledge.jsonl")
        if kb_path.exists():
            size_mb = kb_path.stat().st_size / (1024 * 1024)
            print(f"✅ Knowledge base ({size_mb:.1f} MB)")
            return True
        else:
            print("❌ Knowledge base file not found")
            return False
    except Exception as e:
        print(f"❌ Knowledge base: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 ATS Setup Verification Test")
    print("=" * 60)
    
    tests = [
        ("Python Version", test_python_version),
        ("Core Packages", test_core_imports),
        ("ML Packages", test_ml_imports),
        ("ML Models", test_models),
        ("App Components", test_app_components),
        ("Knowledge Base", test_knowledge_base)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}")
        print("-" * 40)
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 60)
    print("📊 Test Results")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nScore: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 ALL TESTS PASSED!")
        print("✅ System ready for production use")
        print("🚀 Run 'python main.py' to start the application")
    else:
        print(f"\n⚠️ {len(results) - passed} tests failed")
        print("🔧 Please run 'python setup.py' again or check the errors above")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)