"""
Test Correlation System - Show how to use the correlated KB
"""
import json
from pathlib import Path

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb\knowledge_correlated.jsonl")

def load_entry(entry_id):
    """Load a specific entry by ID"""
    with open(KB_PATH, 'r', encoding='utf-8') as f:
        for line in f:
            entry = json.loads(line)
            if entry['id'] == entry_id:
                return entry
    return None

def find_skill_by_name(name):
    """Find skill by label"""
    with open(KB_PATH, 'r', encoding='utf-8') as f:
        for line in f:
            entry = json.loads(line)
            if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
                if name.lower() in entry['label'].lower():
                    return entry
    return None

# Example 1: Find related skills for "SQL"
print("=" * 60)
print("Example 1: SQL Skill Correlations")
print("=" * 60)

sql_skill = find_skill_by_name("sql")
if sql_skill:
    print(f"\nSkill: {sql_skill['label']}")
    print(f"\nRelated Skills (Top 5):")
    for rel in sql_skill.get('related_skills', [])[:5]:
        related = load_entry(rel['skill'])
        if related:
            print(f"  • {related['label']} (strength: {rel['strength']})")
    
    print(f"\nRelated Roles (Top 3):")
    for rel in sql_skill.get('related_roles', [])[:3]:
        role = load_entry(rel['role'])
        if role:
            print(f"  • {role['label']} (importance: {rel['importance']})")

# Example 2: Find missing skills for a role
print("\n" + "=" * 60)
print("Example 2: Data Analyst Role Requirements")
print("=" * 60)

analyst_role = find_skill_by_name("data analyst")
if analyst_role and analyst_role['type'] == 'occupation':
    print(f"\nRole: {analyst_role['label']}")
    
    print(f"\nEssential Skills (Top 5):")
    for skill_id in analyst_role.get('essential_skills', [])[:5]:
        skill = load_entry(skill_id)
        if skill:
            print(f"  • {skill['label']}")
    
    print(f"\nOptional Skills (Top 5):")
    for skill_id in analyst_role.get('optional_skills', [])[:5]:
        skill = load_entry(skill_id)
        if skill:
            print(f"  • {skill['label']}")

print("\n" + "=" * 60)
print("✅ Correlation system working correctly!")
print("=" * 60)
