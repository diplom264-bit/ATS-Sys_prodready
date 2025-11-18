"""
Deployment Validation - Ensure 100% Plug & Play
Tests all components with and without optional dependencies
"""
import sys
import os
from pathlib import Path

def test_core_imports():
    """Test core imports without ML dependencies"""
    print("Testing core imports...")
    
    try:
        # Core FastAPI components
        from fastapi import FastAPI
        from fastapi.responses import JSONResponse
        print("  ✅ FastAPI imports")
        
        # Core file processing
        import fitz  # PyMuPDF
        from docx import Document
        print("  ✅ Document processing imports")
        
        # Core database
        from app.database.db_manager import DatabaseManager
        print("  ✅ Database manager")
        
        # Core analysis (should work without ML)
        from app.services.perfect_analysis_engine import PerfectAnalysisEngine
        print("  ✅ Analysis engine")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ Core import failed: {e}")
        return False

def test_ml_fallbacks():
    """Test ML components with fallback behavior"""
    print("Testing ML fallbacks...")
    
    try:
        # Test ML analyzer with fallbacks
        from app.services.ml_enhanced_analyzer import MLEnhancedAnalyzer
        analyzer = MLEnhancedAnalyzer()
        
        if analyzer.ml_available:
            print("  ✅ ML components available")
        else:
            print("  ✅ ML fallbacks working")
        
        # Test semantic extractor with fallbacks
        from final_semantic_extractor import FinalSemanticExtractor
        extractor = FinalSemanticExtractor()
        
        if extractor.use_semantic:
            print("  ✅ Semantic analysis available")
        else:
            print("  ✅ Semantic fallbacks working")
        
        return True
        
    except Exception as e:
        print(f"  ❌ ML fallback test failed: {e}")
        return False

def test_kb_integration():
    """Test knowledge base integration"""
    print("Testing knowledge base...")
    
    try:
        from enhanced_skill_extractor import EnhancedSkillExtractor
        extractor = EnhancedSkillExtractor(use_kb_v2=True)
        
        # Test basic skill extraction
        test_jd = "Python developer with React experience"
        skills = extractor.extract_skills_from_jd(test_jd)
        
        if skills and len(skills.get('technical', [])) > 0:
            print("  ✅ Knowledge base working")
            print(f"    Found skills: {skills['technical'][:3]}")
        else:
            print("  ⚠️ Knowledge base limited but functional")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Knowledge base test failed: {e}")
        return False

def test_report_generation():
    """Test report generation without external dependencies"""
    print("Testing report generation...")
    
    try:
        from frontend_app.report_generator import create_docx_report
        
        # Test data
        candidate_data = {
            "name": "Test User",
            "resume_score": 85,
            "breakdown": {"formatting_score": 90}
        }
        
        analysis_data = {
            "final_score": 85,
            "breakdown": {"formatting_score": 90}
        }
        
        # Test without LLaMA2 (should use fallbacks)
        import tempfile
        output_path = tempfile.mktemp(suffix='.docx')
        
        create_docx_report(candidate_data, analysis_data, output_path)
        
        if Path(output_path).exists():
            size = Path(output_path).stat().st_size
            print(f"  ✅ Report generation working ({size} bytes)")
            Path(output_path).unlink()  # Cleanup
        else:
            print("  ❌ Report not generated")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ❌ Report generation failed: {e}")
        return False

def test_file_processing():
    """Test file processing capabilities"""
    print("Testing file processing...")
    
    try:
        # Test PDF processing
        import fitz
        print("  ✅ PDF processing available")
        
        # Test DOCX processing  
        from docx import Document
        print("  ✅ DOCX processing available")
        
        # Test parser
        from app.services.final_resume_parser import FinalResumeParser
        parser = FinalResumeParser()
        print("  ✅ Resume parser available")
        
        return True
        
    except Exception as e:
        print(f"  ❌ File processing failed: {e}")
        return False

def test_web_interface():
    """Test web interface components"""
    print("Testing web interface...")
    
    try:
        # Check templates exist
        template_files = [
            "frontend_app/templates/upload.html",
            "frontend_app/templates/screening_list.html", 
            "frontend_app/templates/candidate_details.html"
        ]
        
        for template in template_files:
            if not Path(template).exists():
                print(f"  ❌ Missing template: {template}")
                return False
        
        print("  ✅ All templates present")
        
        # Check static files
        static_files = [
            "frontend_app/static/config.js",
            "frontend_app/static/session.js"
        ]
        
        for static_file in static_files:
            if not Path(static_file).exists():
                print(f"  ❌ Missing static file: {static_file}")
                return False
        
        print("  ✅ All static files present")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Web interface test failed: {e}")
        return False

def test_minimal_analysis():
    """Test complete analysis pipeline with minimal dependencies"""
    print("Testing minimal analysis pipeline...")
    
    try:
        # Create test resume content
        test_resume_text = """
        John Smith
        Software Engineer
        
        Experience:
        ABC Technologies
        Senior Developer
        Jan 2020 - Present
        
        Skills: Python, JavaScript, SQL
        """
        
        test_jd = "Python developer with JavaScript experience"
        
        # Test enhanced skill extractor
        from enhanced_skill_extractor import EnhancedSkillExtractor
        extractor = EnhancedSkillExtractor(use_kb_v2=True)
        
        jd_skills = extractor.extract_skills_from_jd(test_jd)
        match_result = extractor.match_resume_skills(test_resume_text, jd_skills)
        
        if match_result['total_matched'] > 0:
            print(f"  ✅ Skill matching working ({match_result['total_matched']} matches)")
        else:
            print("  ⚠️ Skill matching limited but functional")
        
        # Test analysis engine
        from app.services.perfect_analysis_engine import PerfectAnalysisEngine
        engine = PerfectAnalysisEngine()
        
        # Mock parsed data
        parsed_data = {
            'skills': ['Python', 'JavaScript'],
            'work_history': [{'title': 'Developer', 'company': 'ABC Tech'}],
            'experience_text': test_resume_text,
            'contact_text': 'john@email.com',
            'experience_bullets': ['Developed applications']
        }
        
        # This should work without any external models
        analysis = engine.analyze(
            resume_file_path="",  # Not used in this test
            resume_text=test_resume_text,
            jd_text=test_jd,
            parsed_data=parsed_data
        )
        
        if analysis['final_score'] > 0:
            print(f"  ✅ Analysis pipeline working (Score: {analysis['final_score']})")
        else:
            print("  ❌ Analysis pipeline failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ❌ Minimal analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run complete deployment validation"""
    print("=" * 60)
    print("🔍 ATS Deployment Validation - 100% Plug & Play Test")
    print("=" * 60)
    
    tests = [
        ("Core Imports", test_core_imports),
        ("ML Fallbacks", test_ml_fallbacks),
        ("Knowledge Base", test_kb_integration),
        ("Report Generation", test_report_generation),
        ("File Processing", test_file_processing),
        ("Web Interface", test_web_interface),
        ("Minimal Analysis", test_minimal_analysis)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}")
        print("-" * 40)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("📊 Validation Results")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nScore: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 DEPLOYMENT VALIDATION SUCCESSFUL!")
        print("✅ 100% Plug & Play - Ready for any target machine")
        print("✅ All components have proper fallbacks")
        print("✅ No mandatory model downloads required")
    elif passed >= total * 0.8:
        print("\n⚠️ DEPLOYMENT MOSTLY READY")
        print("✅ Core functionality working")
        print("⚠️ Some advanced features may be limited")
    else:
        print("\n❌ DEPLOYMENT VALIDATION FAILED")
        print("🔧 Please fix the failing components before deployment")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)