"""
KB Correlation Service - Fast lookup service for correlated KB
"""
import json
from pathlib import Path
from typing import List, Dict, Optional

class KBCorrelationService:
    def __init__(self, kb_path: str = "D:\\ATSsys\\knowledge_base\\kb\\knowledge_fixed.jsonl"):
        self.kb_path = Path(kb_path)
        self.skills = {}
        self.roles = {}
        self.label_to_id = {}
        self._load()
    
    def _load(self):
        """Load KB into memory for fast access"""
        with open(self.kb_path, 'r', encoding='utf-8') as f:
            for line in f:
                entry = json.loads(line)
                eid = entry['id']
                label = entry['label'].lower()
                
                if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                    self.skills[eid] = entry
                    self.label_to_id[label] = eid
                elif entry['type'] == 'occupation':
                    self.roles[eid] = entry
                    self.label_to_id[label] = eid
    
    def find_skill(self, name: str) -> Optional[Dict]:
        """Find skill by name with fuzzy matching"""
        name_lower = name.lower()
        
        # Exact match
        skill_id = self.label_to_id.get(name_lower)
        if skill_id:
            return self.skills.get(skill_id)
        
        # Fuzzy match: check if name is substring of any label
        for label, sid in self.label_to_id.items():
            if name_lower in label and sid in self.skills:
                return self.skills[sid]
        
        return None
    
    def find_role(self, name: str) -> Optional[Dict]:
        """Find role by name with fuzzy matching"""
        name_lower = name.lower()
        
        # Exact match
        role_id = self.label_to_id.get(name_lower)
        if role_id:
            return self.roles.get(role_id)
        
        # Fuzzy match: check if name is substring of any label
        for label, rid in self.label_to_id.items():
            if name_lower in label and rid in self.roles:
                return self.roles[rid]
        
        return None
    
    def get_related_skills(self, skill_name: str, top_n: int = 5) -> List[Dict]:
        """Get related skills with strength scores"""
        skill = self.find_skill(skill_name)
        if not skill:
            return []
        
        related = []
        for rel in skill.get('related_skills', [])[:top_n]:
            rel_skill = self.skills.get(rel['skill'])
            if rel_skill:
                related.append({
                    'skill': rel_skill['label'],
                    'strength': rel['strength']
                })
        return related
    
    def get_missing_skills(self, resume_skills: List[str], target_role: str) -> Dict:
        """Identify missing essential/optional skills for a role"""
        role = self.find_role(target_role)
        if not role:
            return {"error": "Role not found"}
        
        # Match resume skills to KB
        matched_ids = set()
        for skill_name in resume_skills:
            skill = self.find_skill(skill_name)
            if skill:
                matched_ids.add(skill['id'])
        
        # Get role requirements (handle both old list and new dict format)
        essential_raw = role.get('essential_skills', [])
        optional_raw = role.get('optional_skills', [])
        
        essential = set([s['skill'] if isinstance(s, dict) else s for s in essential_raw])
        optional = set([s['skill'] if isinstance(s, dict) else s for s in optional_raw])
        
        # Calculate gaps
        missing_essential = essential - matched_ids
        missing_optional = optional - matched_ids
        
        return {
            "role": role['label'],
            "missing_essential": [self.skills[s]['label'] for s in missing_essential if s in self.skills][:10],
            "missing_optional": [self.skills[s]['label'] for s in missing_optional if s in self.skills][:10],
            "coverage": len(matched_ids & essential) / len(essential) if essential else 0
        }
    
    def recommend_skills(self, current_skills: List[str], top_n: int = 5) -> List[Dict]:
        """Recommend skills based on current skill set"""
        recommendations = {}
        
        for skill_name in current_skills:
            skill = self.find_skill(skill_name)
            if not skill:
                continue
            
            for rel in skill.get('related_skills', []):
                sid = rel['skill']
                strength = rel['strength']
                
                if sid not in recommendations:
                    recommendations[sid] = {'strength': strength, 'sources': [skill_name]}
                else:
                    recommendations[sid]['strength'] = max(recommendations[sid]['strength'], strength)
                    recommendations[sid]['sources'].append(skill_name)
        
        # Sort by sources count and strength
        sorted_recs = sorted(
            recommendations.items(),
            key=lambda x: (len(x[1]['sources']), x[1]['strength']),
            reverse=True
        )[:top_n]
        
        return [
            {
                'skill': self.skills[sid]['label'],
                'strength': data['strength'],
                'based_on': data['sources']
            }
            for sid, data in sorted_recs if sid in self.skills
        ]
    
    def match_roles(self, resume_skills: List[str], top_n: int = 3) -> List[Dict]:
        """Find best matching roles for resume skills"""
        skill_ids = set()
        for skill_name in resume_skills:
            skill = self.find_skill(skill_name)
            if skill:
                skill_ids.add(skill['id'])
        
        role_scores = []
        for role_id, role in self.roles.items():
            essential_raw = role.get('essential_skills', [])
            optional_raw = role.get('optional_skills', [])
            
            essential = set([s['skill'] if isinstance(s, dict) else s for s in essential_raw])
            optional = set([s['skill'] if isinstance(s, dict) else s for s in optional_raw])
            
            if not essential:
                continue
            
            essential_match = len(skill_ids & essential) / len(essential)
            optional_match = len(skill_ids & optional) / len(optional) if optional else 0
            
            score = essential_match * 0.7 + optional_match * 0.3
            
            if score > 0:
                role_scores.append({
                    'role': role['label'],
                    'score': round(score, 2),
                    'essential_coverage': round(essential_match, 2)
                })
        
        return sorted(role_scores, key=lambda x: x['score'], reverse=True)[:top_n]

# Singleton instance
_service = None

def get_kb_service() -> KBCorrelationService:
    """Get singleton KB service instance"""
    global _service
    if _service is None:
        _service = KBCorrelationService()
    return _service
