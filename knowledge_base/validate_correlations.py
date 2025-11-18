"""
Validate KB Correlations
Checks that all 4 correlation types are properly structured
"""
import json
from pathlib import Path

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb")

def validate():
    print("🔍 Validating correlations...\n")
    
    with open(KB_PATH / "knowledge_correlated.jsonl", 'r', encoding='utf-8') as f:
        entries = [json.loads(line) for line in f]
    
    skills = [e for e in entries if e['type'] in ['skill', 'skill_onet', 'tech_skill']]
    roles = [e for e in entries if e['type'] == 'occupation']
    
    # Check A: Skill → Skill
    skill_skill = sum(1 for s in skills if s.get('related_skills'))
    print(f"✅ A. Skill → Skill: {skill_skill}/{len(skills)} skills have related skills")
    
    # Check B: Skill → Task
    skill_task = sum(1 for s in skills if s.get('related_tasks'))
    print(f"✅ B. Skill → Task: {skill_task}/{len(skills)} skills have related tasks")
    
    # Check C: Skill → Role
    skill_role = sum(1 for s in skills if s.get('related_roles'))
    print(f"✅ C. Skill → Role: {skill_role}/{len(skills)} skills have related roles")
    
    # Check D: Role → Skills
    role_essential = sum(1 for r in roles if r.get('essential_skills'))
    role_optional = sum(1 for r in roles if r.get('optional_skills'))
    print(f"✅ D. Role → Skills: {role_essential}/{len(roles)} roles have essential skills")
    print(f"   {role_optional}/{len(roles)} roles have optional skills")
    
    # Sample entry
    print("\n📋 Sample skill entry:")
    sample_skill = next((s for s in skills if s.get('related_skills')), None)
    if sample_skill:
        print(f"  ID: {sample_skill['id']}")
        print(f"  Label: {sample_skill['label']}")
        print(f"  Related skills: {len(sample_skill.get('related_skills', []))}")
        print(f"  Related tasks: {len(sample_skill.get('related_tasks', []))}")
        print(f"  Related roles: {len(sample_skill.get('related_roles', []))}")
    
    print("\n📋 Sample role entry:")
    sample_role = next((r for r in roles if r.get('essential_skills')), None)
    if sample_role:
        print(f"  ID: {sample_role['id']}")
        print(f"  Label: {sample_role['label']}")
        print(f"  Essential skills: {len(sample_role.get('essential_skills', []))}")
        print(f"  Optional skills: {len(sample_role.get('optional_skills', []))}")

if __name__ == "__main__":
    validate()
