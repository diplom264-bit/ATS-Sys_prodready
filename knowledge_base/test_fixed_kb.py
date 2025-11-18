"""Quick test of fixed KB quality"""
from kb_correlation_service import KBCorrelationService

kb = KBCorrelationService()

# Test 1: Check if Python exists and has correlations
print("🔍 Test 1: Python skill lookup")
python_skill = kb.find_skill("Python")
if python_skill:
    print(f"  Found: {python_skill['label']} (ID: {python_skill['id']})")
    print(f"  Related skills count: {len(python_skill.get('related_skills', []))}")
    python_related = kb.get_related_skills("Python", top_n=5)
    for r in python_related:
        print(f"    - {r['skill']} ({r['strength']:.2f})")
else:
    print("  ❌ Python not found")

# Test 2: Data Analyst role details
print("\n🔍 Test 2: Data Analyst role")
role = kb.find_role("data analyst")
if role:
    print(f"  Found: {role['label']}")
    print(f"  Essential skills: {len(role.get('essential_skills', []))}")
    print(f"  Optional skills: {len(role.get('optional_skills', []))}")
    
    # Show what skills are required
    for item in role.get('essential_skills', [])[:3]:
        skill_id = item['skill'] if isinstance(item, dict) else item
        skill = kb.skills.get(skill_id)
        if skill:
            print(f"    - {skill['label']} (importance: {item.get('importance', 'N/A') if isinstance(item, dict) else 'N/A'})")

# Test 3: Missing skills analysis
print("\n🔍 Test 3: Missing skills for resume")
resume_skills = ["Python", "SQL", "Excel"]
missing = kb.get_missing_skills(resume_skills, "data analyst")
print(f"  Coverage: {missing.get('coverage', 0):.0%}")
print(f"  Missing essential: {missing.get('missing_essential', [])[:3]}")

# Test 4: Role matching
print("\n🔍 Test 4: Role matching")
roles = kb.match_roles(["Python", "SQL", "pandas", "data analysis", "statistics"], top_n=3)
for r in roles:
    print(f"  - {r['role']}: {r['score']:.0%} (essential: {r['essential_coverage']:.0%})")

print("\n✅ Tests complete")
