"""
Fix KB Correlations - Address the 4 critical problems
"""
import json
from pathlib import Path
from typing import Dict, List

KB_PATH = Path("D:/ATSsys/knowledge_base/kb")

# Problem 1: Filter out junk ESCO meta-skills
JUNK_VERBS = ['use', 'utilise', 'utilize', 'perform', 'apply', 'manage', 'maintain', 
              'interpret', 'understand', 'demonstrate', 'show', 'ensure']

# Problem 2: Manual correlation overrides for key technical skills
# ESCO embeddings create wrong correlations (Python→Scratch), so override manually
MANUAL_CORRELATIONS = {
    'Python (computer programming)': [
        {'skill': 'data science', 'strength': 0.85},
        {'skill': 'machine learning', 'strength': 0.82},
        {'skill': 'deep learning', 'strength': 0.78},
        {'skill': 'artificial intelligence', 'strength': 0.75},
        {'skill': 'natural language processing', 'strength': 0.72},
        {'skill': 'data analysis', 'strength': 0.70},
    ],
    'SQL': [
        {'skill': 'MySQL', 'strength': 0.88},
        {'skill': 'PostgreSQL', 'strength': 0.85},
        {'skill': 'database', 'strength': 0.82},
        {'skill': 'data analysis', 'strength': 0.75},
    ],
    'Java (computer programming)': [
        {'skill': 'object-oriented programming', 'strength': 0.85},
        {'skill': 'software development', 'strength': 0.80},
        {'skill': 'web development', 'strength': 0.75},
    ],
    'JavaScript': [
        {'skill': 'web development', 'strength': 0.85},
        {'skill': 'software development', 'strength': 0.75},
        {'skill': 'HTML', 'strength': 0.70},
    ],
    'React': [
        {'skill': 'JavaScript', 'strength': 0.90},
        {'skill': 'web development', 'strength': 0.85},
        {'skill': 'HTML', 'strength': 0.75},
    ],
    'Angular': [
        {'skill': 'JavaScript', 'strength': 0.88},
        {'skill': 'TypeScript', 'strength': 0.85},
        {'skill': 'web development', 'strength': 0.82},
    ],
    'Node.js': [
        {'skill': 'JavaScript', 'strength': 0.90},
        {'skill': 'web development', 'strength': 0.80},
        {'skill': 'software development', 'strength': 0.75},
    ],
    'Docker': [
        {'skill': 'Kubernetes', 'strength': 0.80},
        {'skill': 'DevOps', 'strength': 0.75},
        {'skill': 'cloud computing', 'strength': 0.70},
    ],
    'AWS': [
        {'skill': 'cloud computing', 'strength': 0.90},
        {'skill': 'DevOps', 'strength': 0.75},
        {'skill': 'software development', 'strength': 0.70},
    ],
    'Azure': [
        {'skill': 'cloud computing', 'strength': 0.90},
        {'skill': 'DevOps', 'strength': 0.75},
        {'skill': 'software development', 'strength': 0.70},
    ],
}

# Problem 3: Core technical roles with O*NET-style importance (using exact KB labels)
CORE_ROLES_LABELS = {
    'data_analyst': {
        'essential': [
            {'skill': 'SQL', 'importance': 0.88},
            {'skill': 'statistics', 'importance': 0.82},
            {'skill': 'Python (computer programming)', 'importance': 0.75},
        ],
        'optional': [
            {'skill': 'R (computer programming)', 'importance': 0.58},
            {'skill': 'Microsoft Excel', 'importance': 0.65},
        ]
    },
    'data_engineer': {
        'essential': [
            {'skill': 'SQL', 'importance': 0.92},
            {'skill': 'Python (computer programming)', 'importance': 0.88},
            {'skill': 'Apache Spark', 'importance': 0.75},
        ],
        'optional': [
            {'skill': 'Apache Kafka', 'importance': 0.60},
            {'skill': 'Java (computer programming)', 'importance': 0.55},
        ]
    },
    'database_administrator': {
        'essential': [
            {'skill': 'SQL', 'importance': 0.95},
            {'skill': 'MySQL', 'importance': 0.85},
            {'skill': 'PostgreSQL', 'importance': 0.80},
        ],
        'optional': [
            {'skill': 'Python (computer programming)', 'importance': 0.55},
            {'skill': 'Linux', 'importance': 0.60},
        ]
    }
}

def find_skill_id(label: str, skills_map: Dict) -> str:
    """Find skill ID by fuzzy label matching with exact match priority"""
    label_lower = label.lower()
    
    # Priority 1: Exact match (case-insensitive)
    for sid, skill in skills_map.items():
        if label_lower == skill['label'].lower():
            return sid
    
    # Priority 2: Substring match, prefer shortest label
    matches = []
    for sid, skill in skills_map.items():
        skill_label = skill['label'].lower()
        if label_lower in skill_label:
            matches.append((sid, len(skill_label)))
    
    if matches:
        matches.sort(key=lambda x: x[1])  # Shortest first
        return matches[0][0]
    
    return None

def is_junk_skill(label: str) -> bool:
    """Check if skill is a junk meta-skill"""
    label_lower = label.lower()
    return any(label_lower.startswith(verb) for verb in JUNK_VERBS)



def apply_manual_correlations(entry: Dict, all_skills: Dict) -> Dict:
    """Apply manual correlation overrides for key technical skills"""
    label = entry.get('label', '')
    
    if label in MANUAL_CORRELATIONS:
        manual_rels = []
        for rel in MANUAL_CORRELATIONS[label]:
            skill_id = find_skill_id(rel['skill'], all_skills)
            if skill_id:
                manual_rels.append({'skill': skill_id, 'strength': rel['strength']})
        
        if manual_rels:
            entry['related_skills'] = manual_rels
            entry['correlation_source'] = 'MANUAL'
    
    return entry

def filter_related_skills(related: List[Dict], all_skills: Dict) -> List[Dict]:
    """Filter out junk skills from related_skills"""
    filtered = []
    for rel in related:
        skill_id = rel.get('skill')
        if skill_id in all_skills:
            label = all_skills[skill_id].get('label', '')
            if not is_junk_skill(label):
                filtered.append(rel)
    return filtered[:10]  # Top 10 only

def override_role_skills(entry: Dict, skills_map: Dict) -> Dict:
    """Override ESCO role skills with curated lists"""
    canonical = entry.get('label', '').lower().replace(' ', '_')
    
    if canonical in CORE_ROLES_LABELS:
        role_data = CORE_ROLES_LABELS[canonical]
        
        # Convert labels to IDs
        essential = []
        for item in role_data['essential']:
            skill_id = find_skill_id(item['skill'], skills_map)
            if skill_id:
                essential.append({'skill': skill_id, 'importance': item['importance']})
        
        optional = []
        for item in role_data['optional']:
            skill_id = find_skill_id(item['skill'], skills_map)
            if skill_id:
                optional.append({'skill': skill_id, 'importance': item['importance']})
        
        entry['essential_skills'] = essential
        entry['optional_skills'] = optional
        entry['source'] = 'CURATED+ESCO'
    
    return entry

def fix_kb():
    """Apply all fixes to KB"""
    input_path = KB_PATH / "knowledge_correlated.jsonl"
    output_path = KB_PATH / "knowledge_fixed.jsonl"
    
    print("🔧 Fixing KB correlations...")
    
    # Load all skills first for filtering
    all_skills = {}
    with open(input_path, 'r', encoding='utf-8') as f:
        for line in f:
            entry = json.loads(line)
            if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                all_skills[entry['id']] = entry
    
    # Process and fix
    fixed_count = 0
    filtered_count = 0
    
    with open(input_path, 'r', encoding='utf-8') as fin:
        with open(output_path, 'w', encoding='utf-8') as fout:
            for line in fin:
                entry = json.loads(line)
                
                # Skip junk skills entirely
                if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                    if is_junk_skill(entry['label']):
                        filtered_count += 1
                        continue
                    
                    # Apply manual correlations first
                    entry = apply_manual_correlations(entry, all_skills)
                    
                    # Filter related skills if not manually overridden
                    if 'related_skills' in entry and entry.get('correlation_source') != 'MANUAL':
                        original_len = len(entry['related_skills'])
                        entry['related_skills'] = filter_related_skills(
                            entry['related_skills'], 
                            all_skills
                        )
                        if len(entry['related_skills']) < original_len:
                            fixed_count += 1
                
                # Override role skills
                elif entry['type'] == 'occupation':
                    entry = override_role_skills(entry, all_skills)
                
                fout.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print(f"✅ Filtered {filtered_count} junk skills")
    print(f"✅ Fixed {fixed_count} correlation lists")
    print(f"✅ Output: {output_path}")

if __name__ == "__main__":
    fix_kb()
