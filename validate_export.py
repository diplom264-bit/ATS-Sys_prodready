"""
Production Export Validation
Validates that all essential files are present and functional
"""
import os
import sys
from pathlib import Path

def validate_file_structure():
    """Validate essential files and directories exist"""
    print("🔍 Validating file structure...")
    
    essential_files = [
        "main.py",
        "setup.py", 
        "requirements.txt",
        "README.md",
        ".gitignore"
    ]
    
    essential_dirs = [
        "app/services",
        "app/services/checkers", 
        "app/services/ml_core",
        "app/database",
        "frontend_app/templates",
        "frontend_app/static",
        "knowledge_base/kb",
        "uploads",
        "reports"
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file in essential_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    for dir in essential_dirs:
        if not Path(dir).exists():
            missing_dirs.append(dir)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    if missing_dirs:
        print(f"❌ Missing directories: {missing_dirs}")
        return False
    
    print("✅ File structure validation passed")
    return True

def validate_imports():
    """Validate critical imports work"""
    print("🔍 Validating critical imports...")
    
    try:
        # Test core service imports
        sys.path.insert(0, str(Path.cwd()))
        
        from app.services.ml_enhanced_analyzer import MLEnhancedAnalyzer
        from app.database.db_manager import DatabaseManager
        from enhanced_skill_extractor import EnhancedSkillExtractor
        from knowledge_base.knowledge_base_engine import KnowledgeBase
        
        print("✅ Core imports validation passed")
        return True
        
    except ImportError as e:
        print(f"❌ Import validation failed: {e}")
        return False

def validate_knowledge_base():
    """Validate knowledge base files"""
    print("🔍 Validating knowledge base...")
    
    kb_files = [
        "knowledge_base/kb/knowledge.jsonl",
        "knowledge_base/kb/metadata.json",
        "knowledge_base/knowledge_base_engine.py"
    ]
    
    for file in kb_files:
        if not Path(file).exists():
            print(f"❌ Missing KB file: {file}")
            return False
    
    # Check KB size
    kb_path = Path("knowledge_base/kb/knowledge.jsonl")
    if kb_path.stat().st_size < 1000000:  # Less than 1MB
        print("⚠️ Knowledge base seems small, may be incomplete")
        return False
    
    print("✅ Knowledge base validation passed")
    return True

def validate_frontend():
    """Validate frontend files"""
    print("🔍 Validating frontend...")
    
    frontend_files = [
        "frontend_app/templates/upload.html",
        "frontend_app/templates/screening_list.html", 
        "frontend_app/templates/candidate_details.html",
        "frontend_app/static/config.js",
        "frontend_app/static/session.js",
        "frontend_app/report_generator.py"
    ]
    
    for file in frontend_files:
        if not Path(file).exists():
            print(f"❌ Missing frontend file: {file}")
            return False
    
    print("✅ Frontend validation passed")
    return True

def main():
    """Run complete validation"""
    print("=" * 60)
    print("🧪 ATS Production Export Validation")
    print("=" * 60)
    
    validations = [
        ("File Structure", validate_file_structure),
        ("Critical Imports", validate_imports),
        ("Knowledge Base", validate_knowledge_base),
        ("Frontend Files", validate_frontend)
    ]
    
    results = []
    for name, validator in validations:
        try:
            result = validator()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} validation error: {e}")
            results.append((name, False))
        print()
    
    print("=" * 60)
    print("📊 Validation Results:")
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("🎉 EXPORT VALIDATION SUCCESSFUL!")
        print("📦 Production package is ready for deployment")
        print("\n🚀 To deploy:")
        print("  1. Copy prod_export folder to target server")
        print("  2. Run: python setup.py")
        print("  3. Run: python main.py")
    else:
        print("⚠️ EXPORT VALIDATION FAILED!")
        print("🔧 Please fix the issues above before deployment")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)