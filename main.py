from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import tempfile
import shutil
import json
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent))

app = FastAPI(
    title="ATS Resume Calculator - Clean",
    description="Streamlined ATS system with KB v2 integration",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
try:
    app.mount("/static", StaticFiles(directory="frontend_app/static"), name="static")
except:
    pass

# Initialize components
from app.services.ml_enhanced_analyzer import MLEnhancedAnalyzer
from app.database.db_manager import DatabaseManager

analyzer = MLEnhancedAnalyzer()
db = DatabaseManager()

# Test enhanced skill extractor at startup
try:
    from enhanced_skill_extractor import EnhancedSkillExtractor
    test_extractor = EnhancedSkillExtractor(use_kb_v2=True)
    print("✅ Enhanced skill extractor available")
except Exception as e:
    print(f"⚠️ Enhanced skill extractor not available: {e}")

# Initialize KB v2
try:
    sys.path.append(str(Path(__file__).parent / "knowledge_base"))
    from knowledge_base_engine import KnowledgeBase
    kb_v2 = KnowledgeBase(kb_path="knowledge_base/kb")
    print("✅ KB v2 loaded")
except Exception as e:
    kb_v2 = None
    print(f"⚠️ KB v2 not available: {e}")

# Frontend Routes
@app.get("/", response_class=HTMLResponse)
async def upload_screen():
    with open("frontend_app/templates/upload.html", encoding='utf-8') as f:
        return HTMLResponse(f.read())

@app.get("/screening", response_class=HTMLResponse)
async def screening_list():
    with open("frontend_app/templates/screening_list.html", encoding='utf-8') as f:
        return HTMLResponse(f.read())

@app.get("/candidate-details", response_class=HTMLResponse)
async def candidate_details():
    with open("frontend_app/templates/candidate_details.html", encoding='utf-8') as f:
        return HTMLResponse(f.read())

# Core API Endpoints
@app.post("/api/parse-jd-file")
async def parse_jd_file(file: UploadFile = File(...)):
    try:
        import fitz
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
        
        doc = fitz.open(tmp_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        Path(tmp_path).unlink()
        
        return JSONResponse({"status": "ok", "text": text})
    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.post("/api/analyze")
async def analyze_resume(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(...),
    resume_data: str = Form(...)
):
    try:
        # Create uploads directory
        uploads_dir = Path("uploads")
        uploads_dir.mkdir(exist_ok=True)
        
        # Save file permanently
        file_path = uploads_dir / f"{str(uuid4())}_{resume_file.filename}"
        with open(file_path, "wb") as f:
            shutil.copyfileobj(resume_file.file, f)
        
        # Generate IDs for session tracking
        jd_id = str(uuid4())
        session_id = str(uuid4())
        resume_id = str(uuid4())
        
        # Save JD to database
        db.save_jd({
            'jd_id': jd_id,
            'session_id': session_id,
            'text': jd_text,
            'title': jd_text.split('\n')[0][:100] if jd_text else 'Job Opening'
        })
        
        # Parse and analyze resume
        parsed = analyzer.parser.parse(str(file_path))
        if parsed['status'] != 'ok':
            file_path.unlink()
            return JSONResponse({"status": "error", "error": parsed.get('error')}, status_code=500)
        
        # Enhanced analysis with KB v2
        result = analyzer.analyze(str(file_path), jd_text)
        if result['status'] != 'ok':
            file_path.unlink()
            return JSONResponse({"status": "error", "error": result.get('error')}, status_code=500)
        
        # Use enhanced skill extractor for better matching
        try:
            from enhanced_skill_extractor import EnhancedSkillExtractor
            extractor = EnhancedSkillExtractor(use_kb_v2=True)
            print("✅ Enhanced skill extractor loaded")
            
            # Extract skills from JD
            jd_skills = extractor.extract_skills_from_jd(jd_text, max_skills=20)
            
            # Get resume text
            resume_text = result.get('extraction', {}).get('text', '')
            if not resume_text:
                # Fallback to preprocessed text
                preprocessed = analyzer.parser.preprocessor.process(str(file_path))
                resume_text = preprocessed.get('clean_text', '')
            
            # Match skills
            match_result = extractor.match_resume_skills(resume_text, jd_skills)
            
            result['skill_match_details'] = {
                'matched': match_result['matched_technical'] + match_result['matched_soft'],
                'missing': match_result['missing_technical'] + match_result['missing_soft'],
                'matched_technical': match_result['matched_technical'],
                'missing_technical': match_result['missing_technical'],
                'matched_soft': match_result['matched_soft'],
                'missing_soft': match_result['missing_soft'],
                'technical_match_rate': match_result['technical_match_rate'],
                'overall_match_rate': match_result['overall_match_rate']
            }
            
            print(f"✅ Enhanced skill matching: {len(match_result['matched_technical'])} technical, {len(match_result['matched_soft'])} soft skills matched")
            print(f"  Technical matched: {match_result['matched_technical'][:3]}...")
            print(f"  Technical missing: {match_result['missing_technical'][:3]}...")
            
        except Exception as e:
            print(f"❌ Enhanced skill extraction failed: {e}")
            import traceback
            traceback.print_exc()
            # Fallback to basic skill extraction
            result['skill_match_details'] = {
                'matched': parsed.get('skills', [])[:5],
                'missing': [],
                'matched_technical': parsed.get('skills', [])[:5],
                'missing_technical': [],
                'matched_soft': [],
                'missing_soft': []
            }
        
        # Save to database
        actual_resume_id = db.save_resume({
            'resume_id': resume_id,
            'jd_id': jd_id,
            'session_id': session_id,
            'name': parsed['name'],
            'email': parsed['email'],
            'phone': parsed['phone'],
            'skills': parsed['skills'],
            'experience_years': parsed.get('experience_years', 0),
            'roles': parsed['job_titles'],
            'education': parsed['degrees'],
            'text': result.get('extraction', {}).get('text', ''),
            'file_path': str(file_path)
        })
        
        # Save match results
        analysis = result['analysis']
        db.save_match(jd_id, actual_resume_id, {
            'session_id': session_id,
            'match_score': analysis['final_score'],
            'grade': analysis['grade'],
            'breakdown': analysis['breakdown'],
            'semantic_score': result.get('semantic_score'),
            'ml_score': result.get('ml_score'),
            'matched_skills': result.get('skill_match_details', {}).get('matched', []),
            'missing_skills': result.get('skill_match_details', {}).get('missing', [])
        })
        
        # Cache complete results with file path
        result['file_path'] = str(file_path)
        db.save_results_cache(jd_id, actual_resume_id, session_id, result)
        
        # Generate report in background to reduce lag
        try:
            import threading
            from frontend_app.report_generator import create_docx_report
            
            def generate_background_report():
                try:
                    from frontend_app.report_generator import generate_personalized_recommendations
                    
                    # Prepare report data
                    candidate_data = {
                        "name": parsed['name'],
                        "resume_score": analysis['final_score'],
                        "breakdown": analysis['breakdown'],
                        "skill_match_details": result.get('skill_match_details', {})
                    }
                    
                    # Generate LLaMA2 recommendations
                    llama_recommendations = generate_personalized_recommendations(candidate_data, analysis)
                    
                    # Store LLaMA2 recommendations in cached results
                    cached_results = db.get_cached_results_by_resume(actual_resume_id)
                    if cached_results:
                        cached_results['llama_recommendations'] = llama_recommendations
                        db.save_results_cache(jd_id, actual_resume_id, session_id, cached_results)
                    
                    enhanced_analysis = candidate_data.copy()
                    enhanced_analysis['_resume_text'] = result.get('extraction', {}).get('text', '')
                    enhanced_analysis['_jd_text'] = jd_text
                    
                    # Generate report file
                    report_dir = Path("reports")
                    report_dir.mkdir(exist_ok=True)
                    report_path = report_dir / f"{actual_resume_id}_report.docx"
                    
                    create_docx_report(candidate_data, enhanced_analysis, str(report_path))
                    
                    # Store report path in database
                    db.save_report_path(actual_resume_id, str(report_path))
                    print(f"✅ Background report with LLaMA2 recommendations generated: {report_path}")
                    
                except Exception as e:
                    print(f"⚠️ Background report generation failed: {e}")
            
            # Start background thread
            thread = threading.Thread(target=generate_background_report, daemon=True)
            thread.start()
            
        except Exception as e:
            print(f"⚠️ Could not start background report generation: {e}")
        
        return JSONResponse({
            "status": "ok",
            "data": {
                "extraction": result['extraction'],
                "analysis": result['analysis'],
                "semantic_score": result.get('semantic_score'),
                "ml_score": result.get('ml_score'),
                "enhanced_feedback": result.get('enhanced_feedback', []),
                "summary": result.get('summary', ''),
                "skill_match_details": result.get('skill_match_details', {}),
                "resume_id": actual_resume_id,
                "session_id": session_id,
                "redirect_to": "/screening"
            }
        })
    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.get("/api/screening-list")
async def get_screening_list(session_id: str = None):
    try:
        results = db.get_screening_list(session_id)
        return JSONResponse({
            "status": "ok",
            "results": results
        })
    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.get("/api/candidate-details/{resume_id}")
async def get_candidate_details(resume_id: str):
    try:
        # Try cached results first
        cached_results = db.get_cached_results_by_resume(resume_id)
        
        if not cached_results:
            # Fallback to basic resume data
            resume_data = db.get_resume(resume_id)
            if not resume_data:
                return JSONResponse({"status": "error", "error": "Candidate not found"}, status_code=404)
            
            # Create basic candidate data from resume
            candidate_data = {
                "name": resume_data.get('name', 'Unknown'),
                "experience_years": resume_data.get('experience_years', 0),
                "job_title": "Software Engineer",
                "req_id": "AUTO-GEN",
                "resume_score": 75,
                "parsing_efficiency": 85,
                "resume_quality": 80,
                "formatting_score": 90,
                "required_skills": {
                    "matched": resume_data.get('skills', [])[:5],
                    "missing": []
                },
                "optional_skills": {
                    "matched": [],
                    "missing": []
                },
                "recommendations": ["Resume parsed successfully", "Consider adding more quantified achievements"],
                "key_findings": "Basic resume analysis completed. Full analysis available after job description matching.",
                "file_path": resume_data.get('file_path', ''),
                "resume_id": resume_id
            }
        else:
            # Process skill matching data
            skill_details = cached_results.get('skill_match_details', {})
            resume_skills = skill_details.get('resume_skills', [])
            jd_skills = skill_details.get('jd_skills', [])
            
            # Use enhanced skill matching from KB V2 - prioritize technical skills
            matched_skills = skill_details.get('matched_technical', []) + skill_details.get('matched_soft', [])
            missing_skills = skill_details.get('missing_technical', []) + skill_details.get('missing_soft', [])
            
            print(f"Debug - Skill details keys: {list(skill_details.keys())}")
            print(f"Debug - Matched technical: {skill_details.get('matched_technical', [])}")
            print(f"Debug - Missing technical: {skill_details.get('missing_technical', [])}")
            
            # If we have enhanced skill details, use them directly
            if not matched_skills and not missing_skills:
                # Fallback: extract from raw skill data
                resume_skill_labels = []
                jd_skill_labels = []
                
                for skill in resume_skills[:10]:
                    if isinstance(skill, dict):
                        label = skill.get('name', skill.get('label', str(skill)))
                    else:
                        label = str(skill)
                    resume_skill_labels.append(label)
                
                for skill in jd_skills[:15]:
                    if isinstance(skill, dict):
                        label = skill.get('name', skill.get('label', str(skill)))
                    else:
                        label = str(skill)
                    jd_skill_labels.append(label)
                
                # Find matched and missing
                matched_skills = list(set(resume_skill_labels) & set(jd_skill_labels))
                missing_skills = list(set(jd_skill_labels) - set(resume_skill_labels))
            
            # Get technical and soft skills separately for better display
            matched_technical = skill_details.get('matched_technical', [])
            missing_technical = skill_details.get('missing_technical', [])
            matched_soft = skill_details.get('matched_soft', [])
            missing_soft = skill_details.get('missing_soft', [])
            
            print(f"Debug - Final skills - Tech matched: {matched_technical}, Tech missing: {missing_technical}")
            
            # Use technical skills as "required" and soft skills as "optional"
            required_matched = matched_technical[:10]
            required_missing = missing_technical[:10]
            optional_matched = matched_soft[:5]
            optional_missing = missing_soft[:5]
            
            # Format cached results for frontend display
            candidate_data = {
                "name": cached_results.get('name', 'Unknown'),
                "experience_years": cached_results.get('experience_years', 0),
                "job_title": "Software Engineer",
                "req_id": "AUTO-GEN",
                "resume_score": int(cached_results.get('analysis', {}).get('final_score', 0)),
                "parsing_efficiency": 85,
                "resume_quality": int(cached_results.get('analysis', {}).get('breakdown', {}).get('resume_quality', 80)),
                "formatting_score": int(cached_results.get('analysis', {}).get('breakdown', {}).get('formatting_score', 90)),
                "required_skills": {
                    "matched": required_matched,
                    "missing": required_missing
                },
                "optional_skills": {
                    "matched": optional_matched,
                    "missing": optional_missing
                },
                "recommendations": cached_results.get('llama_recommendations', cached_results.get('enhanced_feedback', ["Analysis completed successfully"])),
                "key_findings": cached_results.get('summary', 'Comprehensive analysis completed.'),
                "file_path": cached_results.get('file_path', ''),
                "resume_id": resume_id
            }
        
        return JSONResponse({
            "status": "ok",
            "candidate": candidate_data
        })
    except Exception as e:
        print(f"Error in candidate details: {e}")
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.post("/api/generate-report")
async def generate_report(
    data: str = Form(...),
    resume_text: str = Form(None),
    jd_text: str = Form(None)
):
    try:
        from frontend_app.report_generator import create_docx_report
        
        report_data = json.loads(data)
        candidate_data = report_data.get('candidate', {})
        resume_id = candidate_data.get('resume_id')
        
        # Check if pre-generated report exists
        if resume_id:
            report_path = db.get_report_path(resume_id)
            if report_path and Path(report_path).exists():
                print(f"✅ Serving pre-generated report: {report_path}")
                return FileResponse(
                    report_path,
                    media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    filename=f"ATS_Report_{candidate_data.get('name', 'Resume').replace(' ', '_')}.docx"
                )
        
        # Fallback: Generate report on-demand
        print(f"⚠️ No pre-generated report, creating on-demand...")
        
        # Get resume and JD text for LLaMA2 context
        if not resume_text or not jd_text:
            if resume_id:
                cached_results = db.get_cached_results_by_resume(resume_id)
                if cached_results:
                    resume_text = cached_results.get('extraction', {}).get('text', '')
                    jd_data = db.get_jd(cached_results.get('jd_id', ''))
                    jd_text = jd_data.get('text', '') if jd_data else ''
        
        # Add context for LLaMA2 generation
        enhanced_analysis = candidate_data.copy()
        enhanced_analysis['_resume_text'] = resume_text or ''
        enhanced_analysis['_jd_text'] = jd_text or ''
        
        output_path = tempfile.mktemp(suffix='.docx')
        create_docx_report(candidate_data, enhanced_analysis, output_path)
        
        print(f"✅ Generated on-demand report for {candidate_data.get('name', 'candidate')}")
        
        return FileResponse(
            output_path,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            filename=f"ATS_Report_{candidate_data.get('name', 'Resume').replace(' ', '_')}.docx"
        )
    except Exception as e:
        print(f"❌ Report generation error: {e}")
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.get("/download-resume")
async def download_resume(path: str):
    """Download original resume file"""
    try:
        # Handle both absolute and relative paths
        file_path = Path(path)
        
        # If path is not absolute, try relative to current directory
        if not file_path.is_absolute():
            file_path = Path.cwd() / path
        
        # Also try just the filename in uploads directory
        if not file_path.exists():
            filename = Path(path).name
            file_path = Path("uploads") / filename
        
        if not file_path.exists():
            print(f"File not found: {path} (tried: {file_path})")
            return JSONResponse({"status": "error", "error": f"File not found: {path}"}, status_code=404)
        
        # Security check - ensure file is in uploads directory
        try:
            uploads_dir = Path("uploads").resolve()
            resolved_path = file_path.resolve()
            if not str(resolved_path).startswith(str(uploads_dir)):
                print(f"Access denied: {file_path} not in uploads directory")
                return JSONResponse({"status": "error", "error": "Access denied"}, status_code=403)
        except (OSError, ValueError) as e:
            print(f"Invalid path: {path} - {e}")
            return JSONResponse({"status": "error", "error": "Invalid file path"}, status_code=400)
        
        # Determine media type based on file extension
        media_type = 'application/octet-stream'
        if file_path.suffix.lower() == '.pdf':
            media_type = 'application/pdf'
        elif file_path.suffix.lower() in ['.doc', '.docx']:
            media_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        
        print(f"✅ Serving file: {file_path} ({file_path.stat().st_size} bytes)")
        
        return FileResponse(
            path=str(file_path),
            filename=file_path.name,
            media_type=media_type
        )
    except PermissionError as e:
        print(f"❌ Access denied: {path} - {e}")
        return JSONResponse({"status": "error", "error": "Access denied"}, status_code=403)
    except Exception as e:
        print(f"❌ Download error: {e}")
        return JSONResponse({"status": "error", "error": str(e)}, status_code=500)

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": "3.0.0",
        "kb_v2_loaded": kb_v2 is not None,
        "features": ["Streamlined API", "KB v2 Integration", "Real Database Flow", "Resume Download"]
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 ATS Resume Calculator - Clean v3.0")
    print("="*60)
    print("🌐 Upload: http://127.0.0.1:8008/")
    print("📊 Screening: http://127.0.0.1:8008/screening")
    print("👤 Details: http://127.0.0.1:8008/candidate-details")
    print("🔗 API Docs: http://127.0.0.1:8008/docs")
    print("✅ KB v2 Enhanced Skill Matching")
    print("="*60 + "\n")
    uvicorn.run(app, host="127.0.0.1", port=8008)