"""
Correlation Engine - Builds skill-skill, skill-task, skill-role, role-skill correlations
"""
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict

class CorrelationEngine:
    def __init__(self, kb_path: Path):
        self.kb_path = kb_path
        self.skills = {}
        self.roles = {}
        self.tasks = {}
        self.correlations = {
            "skill_to_skill": {},
            "skill_to_task": {},
            "skill_to_role": {},
            "role_to_skills": {}
        }
    
    def load_kb(self):
        """Load existing KB entries"""
        with open(self.kb_path / "knowledge.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                entry = json.loads(line)
                if 'embedding' in entry and entry['embedding']:
                    if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                        self.skills[entry['id']] = entry
                    elif entry['type'] == 'occupation':
                        self.roles[entry['id']] = entry
    
    def load_relations(self):
        """Load ESCO/ONET relations"""
        with open(self.kb_path / "relations.json", "r", encoding="utf-8") as f:
            return json.load(f)
    
    def compute_similarity_matrix(self, embeddings: np.ndarray) -> np.ndarray:
        """Compute pairwise cosine similarity matrix using vectorized operations"""
        # Normalize embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        normalized = embeddings / norms
        # Compute similarity matrix
        return np.dot(normalized, normalized.T)
    
    def build_skill_to_skill(self, threshold=0.55):
        """A. Skill → Related Skills correlation (GPU-accelerated)"""
        skill_ids = list(self.skills.keys())
        print(f"  Computing similarity matrix for {len(skill_ids)} skills...")
        
        # Extract embeddings as matrix
        embeddings = np.array([self.skills[sid]['embedding'] for sid in skill_ids])
        
        # Compute full similarity matrix (vectorized, much faster)
        sim_matrix = self.compute_similarity_matrix(embeddings)
        
        # Extract top-k similar skills for each skill
        print(f"  Extracting top correlations...")
        for i, sid1 in enumerate(skill_ids):
            # Get similarities for this skill (excluding self)
            sims = sim_matrix[i]
            sims[i] = -1  # Exclude self
            
            # Get indices of top similar skills above threshold
            top_indices = np.where(sims >= threshold)[0]
            if len(top_indices) == 0:
                continue
            
            # Sort by similarity and take top 10
            top_indices = top_indices[np.argsort(-sims[top_indices])][:10]
            
            related = [
                {"skill": skill_ids[j], "strength": round(float(sims[j]), 2)}
                for j in top_indices
            ]
            
            if related:
                self.correlations['skill_to_skill'][sid1] = related
    
    def build_skill_to_task(self, relations: Dict):
        """B. Skill → Task correlation (from ESCO essential/optional)"""
        for rel in relations.get('occupation_skills', []):
            skill_uri = rel['skill_uri']
            skill_id = f"skill:{skill_uri.split('/')[-1]}"
            
            if skill_id not in self.skills:
                continue
            
            task_type = rel.get('relation_type', 'optional')
            if skill_id not in self.correlations['skill_to_task']:
                self.correlations['skill_to_task'][skill_id] = []
            
            self.correlations['skill_to_task'][skill_id].append({
                "task": rel['occupation_uri'],
                "type": task_type
            })
    
    def build_skill_to_role(self, relations: Dict):
        """C. Skill → Role correlation"""
        skill_role_map = defaultdict(list)
        
        for rel in relations.get('occupation_skills', []):
            skill_uri = rel['skill_uri']
            occ_uri = rel['occupation_uri']
            skill_id = f"skill:{skill_uri.split('/')[-1]}"
            occ_id = f"occ:{occ_uri.split('/')[-1]}"
            
            if skill_id in self.skills and occ_id in self.roles:
                importance = 0.95 if rel['relation_type'] == 'essential' else 0.6
                skill_role_map[skill_id].append({
                    "role": occ_id,
                    "importance": importance
                })
        
        for skill_id, roles in skill_role_map.items():
            roles.sort(key=lambda x: x['importance'], reverse=True)
            self.correlations['skill_to_role'][skill_id] = roles[:15]
    
    def build_role_to_skills(self, relations: Dict):
        """D. Role → Essential/Optional Skills"""
        role_skills = defaultdict(lambda: {"essential": [], "optional": []})
        
        for rel in relations.get('occupation_skills', []):
            occ_uri = rel['occupation_uri']
            skill_uri = rel['skill_uri']
            occ_id = f"occ:{occ_uri.split('/')[-1]}"
            skill_id = f"skill:{skill_uri.split('/')[-1]}"
            
            if occ_id in self.roles and skill_id in self.skills:
                if rel['relation_type'] == 'essential':
                    role_skills[occ_id]['essential'].append(skill_id)
                else:
                    role_skills[occ_id]['optional'].append(skill_id)
        
        self.correlations['role_to_skills'] = dict(role_skills)
    
    def build_all(self):
        """Build all four correlation types"""
        print("🔗 Building correlations...")
        self.load_kb()
        relations = self.load_relations()
        
        print("  A. Skill → Skill...")
        self.build_skill_to_skill()
        
        print("  B. Skill → Task...")
        self.build_skill_to_task(relations)
        
        print("  C. Skill → Role...")
        self.build_skill_to_role(relations)
        
        print("  D. Role → Skills...")
        self.build_role_to_skills(relations)
        
        return self.correlations
    
    def save(self, output_path: Path):
        """Save correlations"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.correlations, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved correlations to {output_path}")

if __name__ == "__main__":
    kb_path = Path(r"D:\ATSsys\knowledge_base\kb")
    engine = CorrelationEngine(kb_path)
    correlations = engine.build_all()
    engine.save(kb_path / "correlations.json")
