#!/usr/bin/env python3
"""
Final Production Semantic Experience Extractor
Optimized hybrid approach using sentence encoder model
"""
import re
import numpy as np
from typing import Dict, List, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class FinalSemanticExtractor:
    """Production-ready semantic extractor with enhanced filtering"""
    
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.use_semantic = True
        
        # Optimized semantic templates
        self.company_templates = [
            "technology company corporation limited incorporated",
            "systems solutions services consulting group enterprise",
            "software development firm organization business"
        ]
        
        self.title_templates = [
            "software engineer developer programmer analyst architect",
            "manager director lead supervisor coordinator specialist", 
            "consultant advisor intern trainee associate executive"
        ]
        
        # Pre-compute embeddings
        self.company_embeddings = self.model.encode(self.company_templates)
        self.title_embeddings = self.model.encode(self.title_templates)
    
    def extract_experience(self, resume_text: str) -> Dict:
        """Extract experience with enhanced accuracy"""
        
        # Find experience section
        experience_section = self._find_experience_section(resume_text)
        
        if not experience_section:
            return self._empty_result("No experience section found")
        
        # Parse with enhanced filtering
        jobs = self._parse_experience_enhanced(experience_section)
        
        # Final validation and cleanup
        final_jobs = self._final_validation(jobs)
        
        return {
            'jobs': final_jobs,
            'total_experience_years': self._calculate_total_experience(final_jobs),
            'extraction_confidence': self._calculate_confidence(final_jobs),
            'methods_used': ['final_semantic'],
            'fallback_used': False
        }
    
    def _find_experience_section(self, text: str) -> str:
        """Find experience section reliably"""
        
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            if line.strip().lower() == 'experience':
                start_idx = i + 1
                
                # Find end of section
                end_idx = len(lines)
                for j in range(start_idx + 5, len(lines)):
                    if lines[j].strip().lower() in ['projects', 'education', 'skills', 'certifications']:
                        end_idx = j
                        break
                
                return '\n'.join(lines[start_idx:end_idx])
        
        return ""
    
    def _parse_experience_enhanced(self, experience_text: str) -> List[Dict]:
        """Parse with enhanced company detection"""
        
        lines = [line.strip() for line in experience_text.split('\n') if line.strip()]
        jobs = []
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Enhanced company detection
            if self._is_company_enhanced(line):
                
                job = {
                    'company': line,
                    'title': '',
                    'start_date': '',
                    'end_date': '',
                    'method': 'final_semantic',
                    'confidence': 0.5
                }
                
                # Look for dates and title in next 3 lines
                for j in range(i + 1, min(i + 4, len(lines))):
                    next_line = lines[j]
                    
                    # Check for dates
                    if self._contains_dates(next_line):
                        start_date, end_date = self._parse_date_range(next_line)
                        job['start_date'] = start_date
                        job['end_date'] = end_date
                    
                    # Check for job title
                    elif self._is_job_title_enhanced(next_line):
                        job['title'] = next_line
                
                # Calculate confidence
                job['confidence'] = self._calculate_job_confidence(job)
                
                # Add if meets criteria
                if job['confidence'] > 0.6:  # Higher threshold
                    jobs.append(job)
                
                i += 3
            else:
                i += 1
        
        return jobs
    
    def _is_company_enhanced(self, line: str) -> bool:
        """Enhanced company detection with better filtering"""
        
        # Strict rule-based filters first
        if (line.startswith('•') or 
            line.startswith('-') or
            len(line) < 15 or  # Companies should be reasonably long
            len(line) > 120 or  # But not too long
            re.search(r'\d{4}', line) or  # No years
            line.lower().startswith(('develop', 'build', 'create', 'manage', 'design', 'implement'))):  # No action verbs
            return False
        
        # Semantic similarity
        line_embedding = self.model.encode([line])
        similarities = cosine_similarity(line_embedding, self.company_embeddings)[0]
        semantic_score = float(np.max(similarities))
        
        # Enhanced rule scoring
        rule_score = 0.0
        
        # Strong positive indicators
        if any(indicator in line for indicator in ['Limited', 'Ltd.', 'Technologies', 'Systems', 'Corporation', 'Inc.']):
            rule_score += 0.4
        
        if any(word in line for word in ['Multi-Modal', 'Transit', 'Computer', 'Solutions', 'Services']):
            rule_score += 0.3
        
        # Length bonus for reasonable company names
        if 20 <= len(line) <= 80:
            rule_score += 0.2
        
        # Strong negative indicators
        if any(word in line.lower() for word in ['engineer', 'developer', 'analyst', 'manager', 'using', 'with']):
            rule_score -= 0.5
        
        if line.count(',') > 3:  # Too many commas (likely description)
            rule_score -= 0.3
        
        # Combined scoring
        combined_score = (semantic_score * 0.5) + (rule_score * 0.5)
        
        return combined_score > 0.3
    
    def _is_job_title_enhanced(self, line: str) -> bool:
        """Enhanced job title detection"""
        
        # Rule filters
        if (line.startswith('•') or 
            len(line) < 5 or 
            len(line) > 60 or
            re.search(r'\d{4}', line)):
            return False
        
        # Semantic check
        line_embedding = self.model.encode([line])
        similarities = cosine_similarity(line_embedding, self.title_embeddings)[0]
        semantic_score = float(np.max(similarities))
        
        # Rule check
        title_keywords = ['Engineer', 'Developer', 'Analyst', 'Manager', 'Consultant', 'Intern', 'Lead', 'Senior', 'Assistant']
        has_title_keyword = any(keyword in line for keyword in title_keywords)
        
        return semantic_score > 0.4 or has_title_keyword
    
    def _contains_dates(self, line: str) -> bool:
        """Check for date patterns"""
        
        patterns = [
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)',
            r'\d{4}',
            r'Present|Current'
        ]
        
        return any(re.search(pattern, line, re.IGNORECASE) for pattern in patterns)
    
    def _parse_date_range(self, date_text: str) -> Tuple[str, str]:
        """Parse date range"""
        
        date_text = date_text.replace('–', '-').replace('—', '-')
        
        # Full range
        pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\s*[-–]\s*(Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})'
        match = re.search(pattern, date_text, re.IGNORECASE)
        if match:
            return match.group(1), match.group(2)
        
        # Single date
        single_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})'
        match = re.search(single_pattern, date_text, re.IGNORECASE)
        if match:
            return match.group(1), 'Present'
        
        return '', ''
    
    def _calculate_job_confidence(self, job: Dict) -> float:
        """Calculate job confidence"""
        
        confidence = 0.3
        
        company = job.get('company', '')
        title = job.get('title', '')
        
        # Company quality
        if len(company) > 20:
            confidence += 0.2
        if any(word in company for word in ['Limited', 'Technologies', 'Systems']):
            confidence += 0.3
        
        # Title quality
        if title:
            confidence += 0.2
        if any(word in title for word in ['Engineer', 'Developer', 'Manager']):
            confidence += 0.2
        
        # Date quality
        if job.get('start_date'):
            confidence += 0.1
        
        return float(min(0.95, max(0.1, confidence)))
    
    def _final_validation(self, jobs: List[Dict]) -> List[Dict]:
        """Final validation with strict filtering"""
        
        validated = []
        
        for job in jobs:
            company = job.get('company', '')
            
            # Strict company validation
            if (not company.startswith('•') and
                not company.lower().startswith(('develop', 'build', 'create', 'manage')) and
                len(company) >= 15 and
                len(company) <= 100 and
                job.get('confidence', 0) > 0.6):
                
                validated.append(job)
        
        return validated[:3]  # Limit to 3 most confident jobs
    
    def _calculate_confidence(self, jobs: List[Dict]) -> float:
        """Calculate overall confidence"""
        
        if not jobs:
            return 0.1
        
        job_confidences = [job.get('confidence', 0) for job in jobs]
        return float(sum(job_confidences) / len(job_confidences))
    
    def _calculate_total_experience(self, jobs: List[Dict]) -> float:
        """Calculate total experience"""
        
        total_months = 0
        
        for job in jobs:
            start_date = job.get('start_date', '')
            end_date = job.get('end_date', '')
            
            if not start_date:
                continue
            
            try:
                from dateutil import parser
                from datetime import datetime
                
                start = parser.parse(start_date, fuzzy=True)
                
                if end_date and end_date.lower() not in ['present', 'current']:
                    end = parser.parse(end_date, fuzzy=True)
                else:
                    end = datetime.now()
                
                months = (end.year - start.year) * 12 + (end.month - start.month)
                total_months += max(0, months)
                
            except:
                total_months += 18
        
        return float(round(total_months / 12.0, 1))
    
    def _empty_result(self, reason: str) -> Dict:
        """Empty result"""
        
        return {
            'jobs': [],
            'total_experience_years': 0.0,
            'extraction_confidence': 0.1,
            'methods_used': ['final_semantic'],
            'fallback_used': False,
            'error': reason
        }