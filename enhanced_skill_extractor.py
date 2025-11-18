#!/usr/bin/env python3
"""
Enhanced Skill Extractor - Hybrid KB + Technical Dictionary Approach
"""
import re
from typing import Dict, List, Set, Tuple
from app.services.kb_singleton import get_kb_instance
from pathlib import Path

class EnhancedSkillExtractor:
    """Hybrid skill extractor combining KB V2 with technical dictionary"""
    
    def __init__(self, use_kb_v2: bool = True):
        if use_kb_v2:
            # Try to load KB V2 directly
            try:
                # Try multiple possible KB paths
                possible_paths = [
                    Path("knowledge_base/kb"),
                    Path(__file__).parent / "knowledge_base" / "kb",
                    Path(__file__).parent.parent / "knowledge_base" / "kb"
                ]
                
                kb_path = None
                for path in possible_paths:
                    if path.exists() and (path / "knowledge.jsonl").exists():
                        kb_path = path
                        break
                
                if kb_path:
                    from knowledge_base.knowledge_base_engine import KnowledgeBase
                    self.kb = KnowledgeBase(str(kb_path))
                    print(f"✅ Using KB from {kb_path}")
                else:
                    self.kb = get_kb_instance()
                    print("⚠️ KB not found, using fallback")
            except Exception as e:
                print(f"⚠️ KB V2 load failed: {e}, using V1")
                self.kb = get_kb_instance()
        else:
            self.kb = get_kb_instance()
        
        # Curated technical tools dictionary (modern tools missing from ESCO)
        self.tech_tools = {
            # Programming Languages
            'python', 'javascript', 'typescript', 'java', 'c#', 'c++', 'go', 'rust', 'swift', 'kotlin', 'scala', 'ruby', 'php',
            
            # Web Frameworks
            'react', 'angular', 'vue', 'svelte', 'node.js', 'express', 'django', 'flask', 'spring', 'laravel', 'asp.net', '.net',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb', 'sqlite', 'oracle',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'gitlab', 'github', 'terraform', 'ansible',
            
            # Data & Analytics
            'tableau', 'power bi', 'excel', 'pandas', 'numpy', 'spark', 'hadoop', 'kafka', 'airflow', 'snowflake',
            
            # APIs & Architecture
            'rest', 'graphql', 'api', 'microservices', 'grpc', 'soap', 'json', 'xml',
            
            # Microsoft Stack
            'entity framework', 'linq', 'mvc', 'wcf', 'blazor', 'xamarin', 'ssrs', 'ssis', 'ssas'
        }
        
        # Task-oriented terms to filter out from KB results
        self.task_filters = {
            'provide', 'attend', 'consult', 'deploy', 'manage', 'operate', 'use', 'apply', 'implement', 
            'develop', 'design', 'analyse', 'assess', 'identify', 'support', 'execute', 'interpret'
        }
    
    def extract_skills_from_jd(self, jd_text: str, max_skills: int = 20) -> Dict[str, List[str]]:
        """Extract technical and soft skills from job description"""
        
        # 1. Extract technical tools using pattern matching
        tech_skills = self._extract_technical_tools(jd_text)
        
        # 2. Extract domain skills from KB (filtered)
        kb_skills = self._extract_kb_skills(jd_text, max_skills=15)
        
        # 3. Extract soft skills
        soft_skills = self._extract_soft_skills(jd_text)
        
        # 4. Combine and deduplicate
        all_tech = list(set(tech_skills + [s for s in kb_skills if self._is_technical_skill(s)]))
        all_soft = list(set(soft_skills + [s for s in kb_skills if self._is_soft_skill(s)]))
        
        return {
            'technical': all_tech[:15],
            'soft': all_soft[:10],
            'all': (all_tech + all_soft)[:max_skills]
        }
    
    def match_resume_skills(self, resume_text: str, jd_skills: Dict[str, List[str]]) -> Dict:
        """Match resume against extracted JD skills"""
        
        resume_lower = resume_text.lower()
        
        # Match technical skills
        matched_tech = []
        missing_tech = []
        
        for skill in jd_skills['technical']:
            if self._skill_in_text(skill, resume_lower):
                matched_tech.append(skill)
            else:
                missing_tech.append(skill)
        
        # Match soft skills
        matched_soft = []
        missing_soft = []
        
        for skill in jd_skills['soft']:
            if self._skill_in_text(skill, resume_lower):
                matched_soft.append(skill)
            else:
                missing_soft.append(skill)
        
        # Calculate scores
        total_tech = len(jd_skills['technical'])
        total_soft = len(jd_skills['soft'])
        
        tech_score = len(matched_tech) / total_tech if total_tech > 0 else 1.0
        soft_score = len(matched_soft) / total_soft if total_soft > 0 else 1.0
        overall_score = (tech_score * 0.7) + (soft_score * 0.3)  # Weight technical higher
        
        return {
            'matched_technical': matched_tech,
            'missing_technical': missing_tech,
            'matched_soft': matched_soft,
            'missing_soft': missing_soft,
            'technical_match_rate': tech_score,
            'soft_match_rate': soft_score,
            'overall_match_rate': overall_score,
            'total_matched': len(matched_tech) + len(matched_soft),
            'total_required': len(jd_skills['all'])
        }
    
    def _extract_technical_tools(self, text: str) -> List[str]:
        """Extract technical tools using pattern matching"""
        
        found_tools = []
        text_lower = text.lower()
        
        # Direct matching for technical tools
        for tool in self.tech_tools:
            if tool in text_lower:
                # Preserve original casing from text
                pattern = re.compile(re.escape(tool), re.IGNORECASE)
                matches = pattern.findall(text)
                if matches:
                    found_tools.append(matches[0])
        
        # Pattern-based extraction for common formats
        patterns = [
            r'\b(?:Python|Java|JavaScript|TypeScript|C#|C\+\+|Go|Rust|Swift|Kotlin|Scala|Ruby|PHP)\b',
            r'\b(?:React|Angular|Vue|Node\.js|Express|Django|Flask|Spring|Laravel|ASP\.NET|\.NET)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|GitLab|GitHub|Terraform|Ansible)\b',
            r'\b(?:SQL|MySQL|PostgreSQL|MongoDB|Redis|Elasticsearch|Cassandra|DynamoDB|SQLite|Oracle)\b',
            r'\b(?:Tableau|Power BI|Excel|Pandas|NumPy|Spark|Hadoop|Kafka|Airflow|Snowflake)\b',
            r'\b(?:REST|GraphQL|API|Microservices|gRPC|SOAP|JSON|XML)\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_tools.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_tools = []
        for tool in found_tools:
            tool_lower = tool.lower()
            if tool_lower not in seen:
                seen.add(tool_lower)
                unique_tools.append(tool)
        
        return unique_tools
    
    def _extract_kb_skills(self, text: str, max_skills: int = 15) -> List[str]:
        """Extract skills from KB V2 with improved filtering"""
        
        if not self.kb:
            return []
        
        # Search for technical skills first (KB V2 has better type filtering)
        tech_skills = self.kb.search(text, type_filter='technical_skill', top_k=max_skills)
        
        # If not enough, get general skills
        if len(tech_skills) < max_skills:
            general_skills = self.kb.search(text, type_filter='skill', top_k=max_skills - len(tech_skills))
            tech_skills.extend(general_skills)
        
        # Extract skill names (handle both KB V1 and V2 formats)
        filtered_skills = []
        for skill in tech_skills:
            name = skill.get('name', skill.get('label', ''))
            
            # Apply basic filters
            if len(name) < 3 or len(name) > 50:
                continue
                
            # Skip if starts with task verb
            if any(name.lower().startswith(task) for task in self.task_filters):
                continue
            
            filtered_skills.append(name)
            
            if len(filtered_skills) >= max_skills:
                break
        
        return filtered_skills
    
    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extract soft skills using pattern matching"""
        
        soft_skill_patterns = [
            r'\b(?:leadership|management|communication|teamwork|collaboration)\b',
            r'\b(?:problem solving|critical thinking|analytical|creativity)\b',
            r'\b(?:presentation|negotiation|mentoring|coaching)\b',
            r'\b(?:adaptability|flexibility|organization|planning)\b'
        ]
        
        found_soft = []
        for pattern in soft_skill_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_soft.extend(matches)
        
        return list(set(found_soft))
    
    def _is_technical_skill(self, skill: str) -> bool:
        """Check if skill is technical"""
        skill_lower = skill.lower()
        
        # Check against technical tools
        if any(tool in skill_lower for tool in self.tech_tools):
            return True
        
        # Technical indicators
        tech_indicators = [
            'programming', 'software', 'database', 'cloud', 'framework', 
            'library', 'api', 'system', 'platform', 'technology'
        ]
        
        return any(indicator in skill_lower for indicator in tech_indicators)
    
    def _is_soft_skill(self, skill: str) -> bool:
        """Check if skill is soft skill"""
        soft_indicators = [
            'leadership', 'communication', 'teamwork', 'management', 
            'collaboration', 'presentation', 'negotiation', 'mentoring'
        ]
        
        return any(indicator in skill.lower() for indicator in soft_indicators)
    
    def _skill_in_text(self, skill: str, text_lower: str) -> bool:
        """Check if skill is mentioned in text with fuzzy matching"""
        
        skill_lower = skill.lower()
        
        # Direct match
        if skill_lower in text_lower:
            return True
        
        # Word boundary match for multi-word skills
        if len(skill.split()) > 1:
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, text_lower):
                return True
        
        # Partial match for compound skills
        skill_words = skill_lower.split()
        if len(skill_words) > 1:
            return all(word in text_lower for word in skill_words)
        
        return False

# Test function
def test_enhanced_extractor():
    """Test the enhanced skill extractor"""
    
    print("Testing with KB V2...")
    extractor = EnhancedSkillExtractor(use_kb_v2=True)
    
    sample_jd = """
    Senior Software Engineer Position
    
    Requirements:
    - 3+ years of experience in Python and JavaScript development
    - Experience with React and Node.js frameworks
    - Knowledge of SQL databases (PostgreSQL, MySQL)
    - Experience with cloud platforms (AWS, Azure)
    - Familiarity with Docker and Kubernetes
    - Understanding of REST APIs and microservices
    - Experience with Git version control
    - Strong leadership and communication skills
    """
    
    sample_resume = """
    John Smith - Senior Software Engineer
    
    Experience:
    - 5 years of Python development
    - Built web applications using React and Node.js
    - Worked with PostgreSQL databases and SQL queries
    - Deployed applications on AWS cloud platform
    - Used Docker for containerization
    - Implemented REST APIs for microservices
    - Managed code with Git version control
    - Led team of 5 developers with strong communication
    """
    
    print("ENHANCED SKILL EXTRACTOR TEST")
    print("="*50)
    
    # Extract skills from JD
    jd_skills = extractor.extract_skills_from_jd(sample_jd)
    print(f"JD Technical Skills: {jd_skills['technical']}")
    print(f"JD Soft Skills: {jd_skills['soft']}")
    
    # Match against resume
    match_result = extractor.match_resume_skills(sample_resume, jd_skills)
    print(f"\nMatched Technical: {match_result['matched_technical']}")
    print(f"Missing Technical: {match_result['missing_technical']}")
    print(f"Technical Match Rate: {match_result['technical_match_rate']:.2f}")
    print(f"Overall Match Rate: {match_result['overall_match_rate']:.2f}")

if __name__ == "__main__":
    test_enhanced_extractor()