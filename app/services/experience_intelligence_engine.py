#!/usr/bin/env python3
"""
Experience Intelligence Engine - Minimal Implementation
Focuses on structured extraction and achievement analysis
"""
import re
import spacy
from typing import Dict, List, Tuple
from datetime import datetime
from dateutil import parser

class ExperienceIntelligenceEngine:
    """Minimal experience intelligence for immediate deployment"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
        
        self.achievement_patterns = {
            'percentage': r'\d+\.?\d*%',
            'money': r'\$[\d,]+[kmb]?',
            'numbers': r'\d+[\d,]*\+?\s*(users|customers|clients|employees|projects|systems)',
            'time_savings': r'reduced.*?(\d+)\s*(hours?|days?|weeks?|months?)',
            'improvements': r'(increased|improved|enhanced|optimized).*?(\d+\.?\d*%|\d+[\d,]*)'
        }
        
        self.action_verbs = {
            'leadership': ['led', 'managed', 'directed', 'supervised', 'coordinated', 'oversaw'],
            'development': ['developed', 'built', 'created', 'designed', 'implemented', 'architected'],
            'improvement': ['improved', 'optimized', 'enhanced', 'streamlined', 'automated', 'reduced'],
            'collaboration': ['collaborated', 'worked with', 'partnered', 'coordinated with']
        }
    
    def analyze_experience(self, experience_text: str, structured_jobs: List[Dict]) -> Dict:
        """
        Main analysis method
        
        Returns comprehensive experience intelligence
        """
        # Extract achievements
        achievements = self._extract_achievements(experience_text)
        
        # Analyze career progression
        career_analysis = self._analyze_career_progression(structured_jobs)
        
        # Generate key findings
        key_findings = self._generate_key_findings(achievements, career_analysis, structured_jobs)
        
        return {
            'achievements': achievements,
            'career_progression': career_analysis,
            'key_findings': key_findings,
            'experience_summary': self._create_experience_summary(structured_jobs, achievements)
        }
    
    def _extract_achievements(self, experience_text: str) -> Dict:
        """Extract quantified achievements and impact metrics"""
        
        achievements = []
        impact_score = 0
        
        # Split into sentences for analysis
        sentences = re.split(r'[.!?]\s+', experience_text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue
            
            # Check for quantified metrics
            metrics_found = []
            for pattern_name, pattern in self.achievement_patterns.items():
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                if matches:
                    metrics_found.extend([(pattern_name, match) for match in matches])
            
            # Check for action verbs
            action_categories = []
            for category, verbs in self.action_verbs.items():
                if any(verb in sentence.lower() for verb in verbs):
                    action_categories.append(category)
            
            # If sentence has metrics or strong action verbs, it's an achievement
            if metrics_found or action_categories:
                achievement_score = len(metrics_found) * 2 + len(action_categories)
                impact_score += achievement_score
                
                achievements.append({
                    'text': sentence,
                    'metrics': metrics_found,
                    'action_categories': action_categories,
                    'impact_score': achievement_score
                })
        
        # Sort by impact score
        achievements.sort(key=lambda x: x['impact_score'], reverse=True)
        
        return {
            'total_achievements': len(achievements),
            'top_achievements': achievements[:5],  # Top 5 for frontend
            'all_achievements': achievements,
            'overall_impact_score': impact_score,
            'achievement_density': len(achievements) / max(1, len(sentences)) * 100
        }
    
    def _analyze_career_progression(self, structured_jobs: List[Dict]) -> Dict:
        """Analyze career trajectory and progression patterns"""
        
        if not structured_jobs:
            return {'progression_type': 'insufficient_data'}
        
        # Sort jobs by start date
        sorted_jobs = sorted(structured_jobs, key=lambda x: self._parse_date(x.get('start_date', '')))
        
        progression_indicators = {
            'title_progression': 0,
            'company_progression': 0,
            'responsibility_growth': 0
        }
        
        # Analyze title progression
        seniority_levels = {'intern': 1, 'junior': 2, 'associate': 2, 'developer': 3, 
                           'engineer': 3, 'senior': 4, 'lead': 5, 'principal': 6, 
                           'manager': 6, 'director': 7, 'vp': 8}
        
        job_levels = []
        for job in sorted_jobs:
            title = job.get('title', '').lower()
            level = 3  # Default mid-level
            for keyword, value in seniority_levels.items():
                if keyword in title:
                    level = value
                    break
            job_levels.append(level)
        
        # Calculate progression
        if len(job_levels) > 1:
            level_changes = [job_levels[i+1] - job_levels[i] for i in range(len(job_levels)-1)]
            upward_moves = sum(1 for change in level_changes if change > 0)
            progression_indicators['title_progression'] = upward_moves / len(level_changes) * 100
        
        # Calculate total experience
        total_months = 0
        for job in structured_jobs:
            start = self._parse_date(job.get('start_date', ''))
            end = self._parse_date(job.get('end_date', ''))
            if start and end:
                months = (end.year - start.year) * 12 + (end.month - start.month)
                total_months += max(0, months)
        
        total_years = total_months / 12.0
        
        return {
            'total_experience_years': round(total_years, 1),
            'number_of_positions': len(structured_jobs),
            'progression_indicators': progression_indicators,
            'career_trajectory': self._classify_trajectory(progression_indicators),
            'job_stability': self._calculate_job_stability(structured_jobs),
            'seniority_progression': job_levels
        }
    
    def _generate_key_findings(self, achievements: Dict, career_analysis: Dict, structured_jobs: List[Dict]) -> List[str]:
        """Generate key insights for frontend display"""
        
        findings = []
        
        # Achievement-based findings
        if achievements['total_achievements'] >= 5:
            findings.append(f"Strong track record with {achievements['total_achievements']} quantified achievements")
        elif achievements['total_achievements'] >= 2:
            findings.append(f"Moderate achievement documentation with {achievements['total_achievements']} quantified results")
        else:
            findings.append("Limited quantified achievements - consider adding metrics to strengthen profile")
        
        # Experience-based findings
        years = career_analysis.get('total_experience_years', 0)
        if years >= 5:
            findings.append(f"Experienced professional with {years} years in the field")
        elif years >= 2:
            findings.append(f"Mid-level experience with {years} years of professional background")
        else:
            findings.append(f"Early career professional with {years} years of experience")
        
        # Career progression findings
        trajectory = career_analysis.get('career_trajectory', 'stable')
        if trajectory == 'upward':
            findings.append("Demonstrates clear upward career progression")
        elif trajectory == 'lateral':
            findings.append("Shows lateral career movement with skill diversification")
        else:
            findings.append("Stable career path with consistent role progression")
        
        # Job stability findings
        stability = career_analysis.get('job_stability', 'moderate')
        if stability == 'high':
            findings.append("Excellent job stability with long tenure at positions")
        elif stability == 'low':
            findings.append("Frequent job changes - may indicate adaptability or instability")
        
        # Top achievement highlight
        if achievements['top_achievements']:
            top_achievement = achievements['top_achievements'][0]
            findings.append(f"Key achievement: {top_achievement['text'][:100]}...")
        
        return findings[:6]  # Limit to 6 key findings
    
    def _create_experience_summary(self, structured_jobs: List[Dict], achievements: Dict) -> Dict:
        """Create summary for frontend timeline"""
        
        timeline_data = []
        
        for job in structured_jobs:
            # Calculate duration
            start_date = job.get('start_date', '')
            end_date = job.get('end_date', 'Present')
            
            start = self._parse_date(start_date)
            end = self._parse_date(end_date) if end_date != 'Present' else datetime.now()
            
            duration_months = 0
            if start and end:
                duration_months = (end.year - start.year) * 12 + (end.month - start.month)
            
            timeline_data.append({
                'title': job.get('title', 'Unknown Position'),
                'company': job.get('company', 'Unknown Company'),
                'start_date': start_date,
                'end_date': end_date,
                'duration_months': duration_months,
                'duration_display': self._format_duration(duration_months)
            })
        
        return {
            'timeline': timeline_data,
            'total_positions': len(structured_jobs),
            'achievement_highlights': achievements.get('top_achievements', [])[:3],
            'experience_strength': self._calculate_experience_strength(structured_jobs, achievements)
        }
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime"""
        if not date_str or date_str.lower() in ['present', 'current']:
            return datetime.now()
        try:
            return parser.parse(date_str, fuzzy=True)
        except:
            return None
    
    def _classify_trajectory(self, progression_indicators: Dict) -> str:
        """Classify career trajectory"""
        title_prog = progression_indicators.get('title_progression', 0)
        
        if title_prog >= 60:
            return 'upward'
        elif title_prog >= 20:
            return 'mixed'
        else:
            return 'lateral'
    
    def _calculate_job_stability(self, structured_jobs: List[Dict]) -> str:
        """Calculate job stability rating"""
        if not structured_jobs:
            return 'unknown'
        
        total_duration = 0
        for job in structured_jobs:
            start = self._parse_date(job.get('start_date', ''))
            end = self._parse_date(job.get('end_date', ''))
            if start and end:
                months = (end.year - start.year) * 12 + (end.month - start.month)
                total_duration += max(0, months)
        
        avg_duration = total_duration / len(structured_jobs) if structured_jobs else 0
        
        if avg_duration >= 36:  # 3+ years average
            return 'high'
        elif avg_duration >= 18:  # 1.5+ years average
            return 'moderate'
        else:
            return 'low'
    
    def _format_duration(self, months: int) -> str:
        """Format duration for display"""
        if months < 12:
            return f"{months} months"
        else:
            years = months // 12
            remaining_months = months % 12
            if remaining_months == 0:
                return f"{years} year{'s' if years > 1 else ''}"
            else:
                return f"{years} year{'s' if years > 1 else ''}, {remaining_months} months"
    
    def _calculate_experience_strength(self, structured_jobs: List[Dict], achievements: Dict) -> str:
        """Calculate overall experience strength"""
        score = 0
        
        # Job count factor
        job_count = len(structured_jobs)
        if job_count >= 3:
            score += 30
        elif job_count >= 2:
            score += 20
        else:
            score += 10
        
        # Achievement factor
        achievement_count = achievements.get('total_achievements', 0)
        if achievement_count >= 5:
            score += 40
        elif achievement_count >= 2:
            score += 25
        else:
            score += 10
        
        # Experience years factor (estimated)
        if job_count > 0:
            avg_duration = 24  # Assume 2 years average
            total_years = (job_count * avg_duration) / 12
            if total_years >= 5:
                score += 30
            elif total_years >= 2:
                score += 20
            else:
                score += 10
        
        if score >= 80:
            return 'excellent'
        elif score >= 60:
            return 'strong'
        elif score >= 40:
            return 'moderate'
        else:
            return 'developing'