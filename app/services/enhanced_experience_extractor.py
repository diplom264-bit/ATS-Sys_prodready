#!/usr/bin/env python3
"""
Enhanced Experience Extractor
Improved extraction of structured experience data from resumes
"""
import re
import spacy
from typing import Dict, List, Tuple
from datetime import datetime
from dateutil import parser

class EnhancedExperienceExtractor:
    """Enhanced extractor for structured experience data"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
        
        # Date patterns
        self.date_patterns = [
            r'(?i)(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{4}',
            r'\d{1,2}/\d{4}',
            r'\d{4}\s*-\s*\d{4}',
            r'(?i)(present|current)',
            r'\d{4}'
        ]
        
        # Job title indicators
        self.job_indicators = [
            r'(?i)(developer|engineer|analyst|manager|consultant|architect)',
            r'(?i)(lead|senior|junior|principal|associate|intern)',
            r'(?i)(specialist|coordinator|administrator|director|designer)'
        ]
        
        # Company indicators (often followed by location or dates)
        self.company_patterns = [
            r'(?i)at\s+([A-Z][A-Za-z\s&.,]+?)(?:\s*[-–]\s*|\s*,\s*|\s*\(|\s*\d{4}|\s*Jan|\s*Feb|\s*Mar|\s*Apr|\s*May|\s*Jun|\s*Jul|\s*Aug|\s*Sep|\s*Oct|\s*Nov|\s*Dec)',
            r'([A-Z][A-Za-z\s&.,]+?)\s*[-–]\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4})',
            r'([A-Z][A-Za-z\s&.,]+?)\s*,\s*(?:[A-Z][a-z]+|\d{4})'
        ]
    
    def extract_structured_experience(self, resume_text: str) -> Dict:
        """
        Extract structured experience data from resume text
        
        Returns:
        {
            'work_history': [
                {
                    'title': str,
                    'company': str,
                    'start_date': str,
                    'end_date': str,
                    'location': str,
                    'responsibilities': [str]
                }
            ],
            'experience_text': str,
            'total_experience_years': float
        }
        """
        
        # Extract experience section
        experience_section = self._extract_experience_section(resume_text)
        
        if not experience_section:
            return {
                'work_history': [],
                'experience_text': '',
                'total_experience_years': 0.0
            }
        
        # Split into job entries
        job_entries = self._split_job_entries(experience_section)
        
        # Extract structured data from each entry
        work_history = []
        for entry in job_entries:
            job_data = self._extract_job_details(entry)
            if job_data['title'] or job_data['company']:  # Valid if has title or company
                work_history.append(job_data)
        
        # Calculate total experience
        total_years = self._calculate_total_experience(work_history)
        
        return {
            'work_history': work_history,
            'experience_text': experience_section,
            'total_experience_years': total_years
        }
    
    def _extract_experience_section(self, text: str) -> str:
        """Extract the experience section from resume"""
        
        # Multiple patterns to find experience section
        section_patterns = [
            r'(?i)(?:^|\n)((?:work\s+)?experience|employment\s+history|professional\s+experience|career\s+summary)[\s:]*\n(.*?)(?=\n(?:education|skills|projects|certifications|achievements|references)|$)',
            r'(?i)(?:^|\n)(work\s+history)[\s:]*\n(.*?)(?=\n(?:education|skills|projects)|$)',
            r'(?i)(?:^|\n)(professional\s+background)[\s:]*\n(.*?)(?=\n(?:education|skills)|$)'
        ]
        
        for pattern in section_patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                section_text = match.group(2).strip()
                if len(section_text) > 100:  # Must have substantial content
                    return section_text
        
        # Fallback: look for job-like patterns in the text
        job_pattern = r'(?i)(developer|engineer|analyst|manager|consultant|architect|lead|senior|junior)'
        if re.search(job_pattern, text):
            # Return middle portion of text (likely contains experience)
            lines = text.split('\n')
            start_idx = len(lines) // 4  # Skip header
            end_idx = 3 * len(lines) // 4  # Skip footer
            return '\n'.join(lines[start_idx:end_idx])
        
        return ''
    
    def _split_job_entries(self, experience_text: str) -> List[str]:
        """Split experience section into individual job entries"""
        
        # Split by common job entry separators
        separators = [
            r'\n(?=[A-Z][a-z]+\s+(?:Developer|Engineer|Analyst|Manager|Consultant|Architect))',  # Job title at start of line
            r'\n(?=\w+\s+\d{4}\s*[-–]\s*(?:\w+\s+\d{4}|Present))',  # Date range at start
            r'\n(?=[A-Z][A-Za-z\s&.,]+\s*[-–]\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec))',  # Company - Date
            r'\n\n+'  # Double line breaks
        ]
        
        entries = [experience_text]
        
        for separator in separators:
            new_entries = []
            for entry in entries:
                split_entries = re.split(separator, entry)
                new_entries.extend([e.strip() for e in split_entries if e.strip()])
            entries = new_entries
        
        # Filter out very short entries (likely not job entries)
        return [entry for entry in entries if len(entry) > 50]
    
    def _extract_job_details(self, job_entry: str) -> Dict:
        """Extract structured details from a job entry"""
        
        job_data = {
            'title': '',
            'company': '',
            'start_date': '',
            'end_date': '',
            'location': '',
            'responsibilities': []
        }
        
        lines = [line.strip() for line in job_entry.split('\n') if line.strip()]
        
        if not lines:
            return job_data
        
        # First line often contains title and/or company
        first_line = lines[0]
        
        # Extract title (look for job indicators)
        title_match = None
        for pattern in self.job_indicators:
            match = re.search(pattern, first_line, re.IGNORECASE)
            if match:
                # Expand to get full title
                title_match = re.search(r'([A-Za-z\s]+(?:Developer|Engineer|Analyst|Manager|Consultant|Architect|Lead|Senior|Junior|Specialist|Coordinator|Administrator|Director|Designer)[A-Za-z\s]*)', first_line, re.IGNORECASE)
                if title_match:
                    job_data['title'] = title_match.group(1).strip()
                break
        
        # Extract company
        company_match = None
        for pattern in self.company_patterns:
            match = re.search(pattern, job_entry)
            if match:
                company_name = match.group(1).strip()
                # Clean up company name
                company_name = re.sub(r'\s*[-–]\s*.*$', '', company_name)  # Remove trailing info
                company_name = re.sub(r'\s*,\s*.*$', '', company_name)     # Remove location
                if len(company_name) > 2 and not any(word in company_name.lower() for word in ['developer', 'engineer', 'analyst']):
                    job_data['company'] = company_name
                    break
        
        # Extract dates
        dates = []
        for pattern in self.date_patterns:
            matches = re.findall(pattern, job_entry)
            dates.extend(matches)
        
        if dates:
            # Clean and sort dates
            clean_dates = []
            for date in dates:
                if isinstance(date, tuple):
                    date = date[0] if date[0] else date[1] if len(date) > 1 else ''
                if date and date.lower() not in ['present', 'current']:
                    clean_dates.append(date)
            
            if clean_dates:
                job_data['start_date'] = clean_dates[0]
                if len(clean_dates) > 1:
                    job_data['end_date'] = clean_dates[-1]
                elif any(word in job_entry.lower() for word in ['present', 'current']):
                    job_data['end_date'] = 'Present'
        
        # Extract responsibilities (bullet points)
        responsibilities = []
        for line in lines[1:]:  # Skip first line (title/company)
            if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                resp = line[1:].strip()
                if len(resp) > 10:  # Meaningful responsibility
                    responsibilities.append(resp)
            elif len(line) > 20 and not any(char.isdigit() for char in line[:10]):  # Long line without dates
                responsibilities.append(line)
        
        job_data['responsibilities'] = responsibilities[:5]  # Limit to top 5
        
        return job_data
    
    def _calculate_total_experience(self, work_history: List[Dict]) -> float:
        """Calculate total years of experience"""
        
        total_months = 0
        
        for job in work_history:
            start_date = job.get('start_date', '')
            end_date = job.get('end_date', '')
            
            if not start_date:
                continue
            
            try:
                start = parser.parse(start_date, fuzzy=True)
                
                if end_date and end_date.lower() not in ['present', 'current']:
                    end = parser.parse(end_date, fuzzy=True)
                else:
                    end = datetime.now()
                
                months = (end.year - start.year) * 12 + (end.month - start.month)
                total_months += max(0, months)
                
            except:
                # If date parsing fails, estimate based on typical job duration
                total_months += 24  # Assume 2 years per job
        
        return round(total_months / 12.0, 1)
    
    def extract_achievements(self, experience_text: str) -> List[Dict]:
        """Extract achievements with metrics from experience text"""
        
        achievements = []
        
        # Achievement patterns
        metric_patterns = {
            'percentage': r'\d+\.?\d*%',
            'money': r'\$[\d,]+[kmb]?',
            'numbers': r'\d+[\d,]*\+?\s*(users|customers|clients|employees|projects|systems|applications)',
            'time': r'(\d+)\s*(hours?|days?|weeks?|months?)',
            'improvement': r'(increased|improved|enhanced|reduced|optimized).*?(\d+\.?\d*%|\d+[\d,]*)'
        }
        
        sentences = re.split(r'[.!?]\s+', experience_text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
            
            # Check for metrics
            metrics_found = []
            for metric_type, pattern in metric_patterns.items():
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                if matches:
                    metrics_found.extend([(metric_type, match) for match in matches])
            
            # Check for action verbs
            action_verbs = ['developed', 'built', 'created', 'led', 'managed', 'improved', 'implemented']
            has_action = any(verb in sentence.lower() for verb in action_verbs)
            
            if metrics_found or (has_action and len(sentence) > 30):
                achievements.append({
                    'text': sentence,
                    'metrics': metrics_found,
                    'has_action_verb': has_action,
                    'score': len(metrics_found) * 2 + (1 if has_action else 0)
                })
        
        # Sort by score and return top achievements
        achievements.sort(key=lambda x: x['score'], reverse=True)
        return achievements[:10]