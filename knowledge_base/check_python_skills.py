"""Check which Python-related skills exist in KB"""
import json
from pathlib import Path

KB_PATH = Path("D:/ATSsys/knowledge_base/kb/knowledge_fixed.jsonl")

python_related = ['pandas', 'numpy', 'django', 'flask', 'tensorflow', 'pytorch', 
                  'scikit', 'scipy', 'matplotlib', 'jupyter', 'anaconda',
                  'data analysis', 'machine learning', 'deep learning', 
                  'artificial intelligence', 'natural language processing']

skills = {}
with open(KB_PATH, 'r', encoding='utf-8') as f:
    for line in f:
        entry = json.loads(line)
        if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
            skills[entry['label'].lower()] = entry['label']

print("Python-related skills found in KB:\n")
for term in python_related:
    matches = [label for key, label in skills.items() if term.lower() in key]
    if matches:
        print(f"'{term}' -> {matches[:3]}")
    else:
        print(f"'{term}' -> NOT FOUND")
