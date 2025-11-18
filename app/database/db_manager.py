"""
Database Manager - SQLite for JD and Resume storage
"""
import sqlite3
import json
from pathlib import Path
from typing import Dict, List, Optional

class DatabaseManager:
    """Manage JD and Resume storage"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = str(Path(__file__).parent / "ats.db")
        self.db_path = db_path
        self._init_db()
    
    def _get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def _init_db(self):
        """Initialize database tables with session tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # JD table with session_id
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id TEXT PRIMARY KEY,
                session_id TEXT,
                title TEXT,
                company TEXT,
                location TEXT,
                job_type TEXT,
                description TEXT,
                responsibilities TEXT,
                qualifications TEXT,
                education TEXT,
                benefits TEXT,
                must_have TEXT,
                nice_to_have TEXT,
                min_experience_years INTEGER,
                text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Resume table with session_id and jd_id
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                jd_id TEXT,
                session_id TEXT,
                name TEXT,
                email TEXT,
                phone TEXT,
                skills TEXT,
                experience_years INTEGER,
                roles TEXT,
                education TEXT,
                text TEXT,
                file_path TEXT,
                file_hash TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (jd_id) REFERENCES job_descriptions(id) ON DELETE CASCADE
            )
        """)
        
        # Match results table with session_id and CASCADE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS match_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jd_id TEXT,
                resume_id TEXT,
                session_id TEXT,
                match_score REAL,
                grade TEXT,
                match_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (jd_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
                FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE
            )
        """)
        
        # Results cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results_cache (
                id TEXT PRIMARY KEY,
                jd_id TEXT,
                resume_id TEXT,
                session_id TEXT,
                analysis_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (jd_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
                FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE
            )
        """)
        
        # Add columns if they don't exist (migration)
        try:
            cursor.execute("ALTER TABLE job_descriptions ADD COLUMN content_hash TEXT")
        except:
            pass
        try:
            cursor.execute("ALTER TABLE resumes ADD COLUMN file_path TEXT")
        except:
            pass
        try:
            cursor.execute("ALTER TABLE resumes ADD COLUMN file_hash TEXT")
        except:
            pass
        try:
            cursor.execute("ALTER TABLE resumes ADD COLUMN report_path TEXT")
        except:
            pass
        
        conn.commit()
        conn.close()
    
    def save_jd(self, jd: Dict) -> bool:
        """Save job description with content hash for change detection"""
        import hashlib
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Generate content hash
        content_hash = hashlib.md5(jd.get('text', '').encode()).hexdigest()
        
        # Check if JD content changed
        cursor.execute("SELECT content_hash FROM job_descriptions WHERE id = ?", (jd['jd_id'],))
        existing = cursor.fetchone()
        
        if existing and existing[0] != content_hash:
            # JD content changed - clear related cache
            cursor.execute("DELETE FROM results_cache WHERE jd_id = ?", (jd['jd_id'],))
        
        cursor.execute("""
            INSERT OR REPLACE INTO job_descriptions 
            (id, session_id, title, company, location, job_type, description, responsibilities, 
             qualifications, education, benefits, must_have, nice_to_have, min_experience_years, text, content_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            jd['jd_id'],
            jd.get('session_id'),
            jd.get('title', 'Job Opening'),
            jd.get('company', ''),
            jd.get('location', ''),
            jd.get('job_type', 'Full-time'),
            jd.get('description', ''),
            json.dumps(jd.get('responsibilities', [])),
            json.dumps(jd.get('qualifications', [])),
            jd.get('education', ''),
            json.dumps(jd.get('benefits', [])),
            json.dumps(jd.get('must_have', [])),
            json.dumps(jd.get('nice_to_have', [])),
            jd.get('min_experience_years', 0),
            jd.get('text', ''),
            content_hash
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_jd(self, jd_id: str) -> Optional[Dict]:
        """Get job description"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM job_descriptions WHERE id = ?", (jd_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            'jd_id': row['id'],
            'session_id': row['session_id'],
            'title': row['title'],
            'text': row['text']
        }
    
    def list_jds(self) -> List[Dict]:
        """List all JDs"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, title, created_at FROM job_descriptions ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        
        return [{'id': r[0], 'title': r[1], 'created_at': r[2]} for r in rows]
    
    def save_resume(self, resume: Dict) -> str:
        """Save resume with file metadata and delink logic"""
        import hashlib
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Generate file hash
        file_hash = hashlib.md5(resume.get('text', '').encode()).hexdigest()
        
        # Check for existing resume with same hash but different JD
        cursor.execute("""
            SELECT id, jd_id FROM resumes WHERE file_hash = ? AND jd_id != ?
        """, (file_hash, resume.get('jd_id')))
        existing_different_jd = cursor.fetchone()
        
        if existing_different_jd:
            # Delink from old JD and update
            cursor.execute("""
                UPDATE resumes SET jd_id=?, session_id=? WHERE id=?
            """, (resume.get('jd_id'), resume.get('session_id'), existing_different_jd[0]))
            
            # Clear old cache
            cursor.execute("DELETE FROM results_cache WHERE resume_id = ?", (existing_different_jd[0],))
            
            conn.commit()
            conn.close()
            return existing_different_jd[0]
        
        # Insert new resume
        cursor.execute("""
            INSERT OR REPLACE INTO resumes 
            (id, jd_id, session_id, name, email, phone, skills, experience_years, roles, education, text, file_path, file_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            resume['resume_id'],
            resume.get('jd_id'),
            resume.get('session_id'),
            resume.get('name', 'Unknown'),
            resume.get('email', ''),
            resume.get('phone', ''),
            json.dumps(resume.get('skills', [])),
            resume.get('experience_years', 0),
            json.dumps(resume.get('roles', [])),
            json.dumps(resume.get('education', [])),
            resume.get('text', ''),
            resume.get('file_path', ''),
            file_hash
        ))
        
        conn.commit()
        conn.close()
        return resume['resume_id']
    
    def get_resume(self, resume_id: str) -> Optional[Dict]:
        """Get resume"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            'resume_id': row['id'],
            'name': row['name'],
            'email': row['email'],
            'phone': row['phone'],
            'skills': json.loads(row['skills']) if row['skills'] else [],
            'experience_years': row['experience_years'],
            'roles': json.loads(row['roles']) if row['roles'] else [],
            'education': json.loads(row['education']) if row['education'] else [],
            'text': row['text']
        }
    
    def list_resumes(self) -> List[Dict]:
        """List all resumes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, name, email, created_at FROM resumes ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        
        return [{'id': r[0], 'name': r[1], 'email': r[2], 'created_at': r[3]} for r in rows]
    
    def save_match(self, jd_id: str, resume_id: str, match_data: Dict) -> bool:
        """Save match result with session_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO match_results (jd_id, resume_id, session_id, match_score, grade, match_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            jd_id,
            resume_id,
            match_data.get('session_id'),
            match_data.get('match_score', 0),
            match_data.get('grade', 'F'),
            json.dumps(match_data)
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_batch_results(self, jd_id: str) -> List[Dict]:
        """Get all match results for a JD"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT mr.*, r.name, r.email 
            FROM match_results mr
            JOIN resumes r ON mr.resume_id = r.id
            WHERE mr.jd_id = ?
            ORDER BY mr.match_score DESC
        """, (jd_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_batch_results_by_session(self, session_id: str) -> List[Dict]:
        """Get all match results for a session"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT mr.*, r.name, r.email 
            FROM match_results mr
            JOIN resumes r ON mr.resume_id = r.id
            WHERE mr.session_id = ?
            ORDER BY mr.match_score DESC
        """, (session_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_resumes_by_jd(self, jd_id: str) -> List[Dict]:
        """Get all resumes for a JD"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM resumes WHERE jd_id = ? ORDER BY created_at DESC
        """, (jd_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_cached_results_by_resume(self, resume_id: str) -> Optional[Dict]:
        """Get cached analysis results by resume ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT rc.analysis_data, r.name, r.experience_years, r.file_path
            FROM results_cache rc
            JOIN resumes r ON rc.resume_id = r.id
            WHERE rc.resume_id = ?
        """, (resume_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            analysis_data = json.loads(row['analysis_data'])
            return {
                "name": row['name'],
                "experience_years": row['experience_years'] or 0,
                "file_path": row['file_path'],
                **analysis_data
            }
        return None
    
    def save_results_cache(self, jd_id: str, resume_id: str, session_id: str, analysis_data: Dict) -> bool:
        """Save complete analysis results for session review"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cache_id = f"{jd_id}_{resume_id}"
        
        cursor.execute("""
            INSERT OR REPLACE INTO results_cache (id, jd_id, resume_id, session_id, analysis_data)
            VALUES (?, ?, ?, ?, ?)
        """, (cache_id, jd_id, resume_id, session_id, json.dumps(analysis_data)))
        
        conn.commit()
        conn.close()
        return True
    
    def get_cached_results(self, jd_id: str, resume_id: str) -> Optional[Dict]:
        """Get cached analysis results"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cache_id = f"{jd_id}_{resume_id}"
        cursor.execute("SELECT analysis_data FROM results_cache WHERE id = ?", (cache_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row['analysis_data'])
        return None
    
    def get_screening_list(self, session_id: str = None) -> List[Dict]:
        """Get screening list for display - no duplicates"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if session_id:
            cursor.execute("""
                SELECT DISTINCT r.id as resume_id, r.name, r.experience_years, 
                       MAX(mr.match_score) as match_score, mr.grade, r.file_path
                FROM match_results mr
                JOIN resumes r ON mr.resume_id = r.id
                WHERE mr.session_id = ?
                GROUP BY r.id, r.name, r.experience_years, r.file_path
                ORDER BY MAX(mr.match_score) DESC
            """, (session_id,))
        else:
            cursor.execute("""
                SELECT DISTINCT r.id as resume_id, r.name, r.experience_years, 
                       MAX(mr.match_score) as match_score, mr.grade, r.file_path
                FROM match_results mr
                JOIN resumes r ON mr.resume_id = r.id
                GROUP BY r.id, r.name, r.experience_years, r.file_path
                ORDER BY MAX(mr.created_at) DESC
            """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def save_report_path(self, resume_id: str, report_path: str) -> bool:
        """Save pre-generated report path"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE resumes SET report_path = ? WHERE id = ?",
            (report_path, resume_id)
        )
        
        conn.commit()
        conn.close()
        return True
    
    def get_report_path(self, resume_id: str) -> Optional[str]:
        """Get pre-generated report path"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT report_path FROM resumes WHERE id = ?", (resume_id,))
        row = cursor.fetchone()
        conn.close()
        
        return row[0] if row and row[0] else None
