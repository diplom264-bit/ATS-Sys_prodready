"""
Build Knowledge Base with Proper Correlations
Implements the 4 correlation types: skill-skill, skill-task, skill-role, role-skills
"""
import json
from pathlib import Path
from correlation_engine import CorrelationEngine

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb")
OUTPUT_PATH = KB_PATH / "knowledge_correlated.jsonl"

def enhance_entries_with_correlations():
    """Add correlations to each KB entry"""
    print("📚 Loading KB and correlations...")
    
    # Load correlations
    corr_path = KB_PATH / "correlations.json"
    if not corr_path.exists():
        print("⚠️ Correlations not found. Building...")
        engine = CorrelationEngine(KB_PATH)
        correlations = engine.build_all()
        engine.save(corr_path)
    else:
        with open(corr_path, 'r', encoding='utf-8') as f:
            correlations = json.load(f)
    
    # Process entries
    print("🔄 Enhancing entries...")
    count = 0
    with open(KB_PATH / "knowledge.jsonl", 'r', encoding='utf-8') as fin:
        with open(OUTPUT_PATH, 'w', encoding='utf-8') as fout:
            for line in fin:
                entry = json.loads(line)
                entry_id = entry['id']
                
                # Add correlations based on type
                if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                    entry['related_skills'] = correlations['skill_to_skill'].get(entry_id, [])
                    entry['related_tasks'] = correlations['skill_to_task'].get(entry_id, [])
                    entry['related_roles'] = correlations['skill_to_role'].get(entry_id, [])
                
                elif entry['type'] == 'occupation':
                    role_skills = correlations['role_to_skills'].get(entry_id, {})
                    entry['essential_skills'] = role_skills.get('essential', [])
                    entry['optional_skills'] = role_skills.get('optional', [])
                
                fout.write(json.dumps(entry, ensure_ascii=False) + '\n')
                count += 1
    
    print(f"✅ Enhanced {count} entries")
    print(f"📁 Output: {OUTPUT_PATH}")

if __name__ == "__main__":
    enhance_entries_with_correlations()
