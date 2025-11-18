"""Debug skill ID mapping"""
import json
from pathlib import Path

KB_PATH = Path("D:/ATSsys/knowledge_base/kb")

# Load all skills
skills = {}
with open(KB_PATH / "knowledge_correlated.jsonl", 'r', encoding='utf-8') as f:
    for line in f:
        entry = json.loads(line)
        if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
            skills[entry['id']] = entry

# Test the mapping logic
test_labels = ['sql', 'data analysis', 'microsoft excel', 'python', 'statistics', 'power bi', 'tableau']

print("🔍 Testing skill label matching:\n")
for label in test_labels:
    label_lower = label.lower()
    matches = []
    
    for sid, skill in skills.items():
        skill_label = skill['label'].lower()
        if label_lower == skill_label or label_lower in skill_label:
            matches.append((sid, skill['label']))
    
    print(f"'{label}' -> {len(matches)} matches")
    for sid, slabel in matches[:3]:
        print(f"  - {slabel} ({sid[:20]}...)")
    print()
