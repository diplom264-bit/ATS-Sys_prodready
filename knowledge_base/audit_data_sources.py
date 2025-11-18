"""
Complete Data Source Audit for KB V2
Analyzes all available data before building
"""
import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\ATSsys\databak_resources")
EXT_PATH = Path(r"D:\ATSsys\version_4\knowledge_base\kb_extension.jsonl")

print("="*80)
print("DATA SOURCE AUDIT FOR KB V2")
print("="*80)

sources = {}

# 1. Technology Skills (O*NET)
print("\n[1] O*NET Technology Skills")
try:
    df = pd.read_excel(ROOT / "Technology Skills.xlsx")
    sources['tech_skills'] = {
        'file': 'Technology Skills.xlsx',
        'rows': len(df),
        'columns': list(df.columns),
        'unique_skills': df['Commodity Title'].nunique() if 'Commodity Title' in df.columns else 0,
        'sample': df['Commodity Title'].head(5).tolist() if 'Commodity Title' in df.columns else []
    }
    print(f"  Rows: {len(df):,}")
    print(f"  Unique Skills: {sources['tech_skills']['unique_skills']:,}")
    print(f"  Columns: {', '.join(df.columns[:5])}")
    print(f"  Sample: {sources['tech_skills']['sample'][:3]}")
except Exception as e:
    print(f"  ERROR: {e}")

# 2. ESCO Skills
print("\n[2] ESCO Skills")
try:
    df = pd.read_csv(ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "skills_en.csv")
    sources['esco_skills'] = {
        'file': 'skills_en.csv',
        'rows': len(df),
        'columns': list(df.columns),
        'skill_types': df['skillType'].value_counts().to_dict() if 'skillType' in df.columns else {},
        'sample': df['preferredLabel'].head(5).tolist() if 'preferredLabel' in df.columns else []
    }
    print(f"  Rows: {len(df):,}")
    print(f"  Skill Types: {sources['esco_skills']['skill_types']}")
    print(f"  Sample: {sources['esco_skills']['sample'][:3]}")
except Exception as e:
    print(f"  ERROR: {e}")

# 3. ESCO Occupations
print("\n[3] ESCO Occupations")
try:
    df = pd.read_csv(ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "occupations_en.csv")
    sources['esco_occupations'] = {
        'file': 'occupations_en.csv',
        'rows': len(df),
        'sample': df['preferredLabel'].head(5).tolist() if 'preferredLabel' in df.columns else []
    }
    print(f"  Rows: {len(df):,}")
    print(f"  Sample: {sources['esco_occupations']['sample'][:3]}")
except Exception as e:
    print(f"  ERROR: {e}")

# 4. ESCO Occupation-Skill Relations
print("\n[4] ESCO Occupation-Skill Relations")
try:
    df = pd.read_csv(ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "occupationSkillRelations_en.csv")
    sources['occ_skill_relations'] = {
        'file': 'occupationSkillRelations_en.csv',
        'rows': len(df),
        'relation_types': df['relationType'].value_counts().to_dict() if 'relationType' in df.columns else {}
    }
    print(f"  Rows: {len(df):,}")
    print(f"  Relation Types: {sources['occ_skill_relations']['relation_types']}")
except Exception as e:
    print(f"  ERROR: {e}")

# 5. KB Extension (Our curated list)
print("\n[5] KB Extension (Curated)")
try:
    import json
    with open(EXT_PATH, 'r', encoding='utf-8') as f:
        ext = [json.loads(line) for line in f]
    sources['kb_extension'] = {
        'file': 'kb_extension.jsonl',
        'rows': len(ext),
        'sample': [e['label'] for e in ext[:5]]
    }
    print(f"  Rows: {len(ext):,}")
    print(f"  Sample: {sources['kb_extension']['sample'][:3]}")
except Exception as e:
    print(f"  ERROR: {e}")

# 6. Job Descriptions (sample only)
print("\n[6] Job Descriptions")
try:
    df = pd.read_csv(ROOT / "job_descriptions.csv", nrows=1000)
    sources['job_descriptions'] = {
        'file': 'job_descriptions.csv',
        'total_size': '1.7GB',
        'sample_rows': len(df),
        'columns': list(df.columns),
        'has_skills': 'skills' in df.columns
    }
    print(f"  File Size: 1.7GB (1.6M+ jobs)")
    print(f"  Sample Rows: {len(df):,}")
    print(f"  Has Skills Column: {sources['job_descriptions']['has_skills']}")
except Exception as e:
    print(f"  ERROR: {e}")

# Summary
print("\n" + "="*80)
print("SUMMARY")
print("="*80)

total_skills = 0
for key, data in sources.items():
    if 'rows' in data:
        total_skills += data['rows']
        print(f"{data['file']:40s}: {data['rows']:>8,} rows")

print(f"\nTotal Available: {total_skills:,} entries")

# Recommendations
print("\n" + "="*80)
print("RECOMMENDED KB V2 COMPOSITION")
print("="*80)

print("""
PRIMARY SOURCES (High Quality):
1. KB Extension (421 entries)
   - Manually curated
   - Modern tech stack
   - Zero noise
   
2. O*NET Technology Skills (~32K unique)
   - Pure technical skills
   - No task descriptions
   - Industry standard

3. ESCO Skills - Technical Only (~3K filtered)
   - Filter by skillType
   - Keep technical/digital only
   - Has aliases and descriptions

4. ESCO Occupations (3K entries)
   - Job roles for matching
   - Essential for role-based recommendations

SECONDARY SOURCES (Optional):
5. ESCO Occupation-Skill Relations (129K)
   - Maps skills to roles
   - Essential/Optional classification
   - Use for recommendations

6. Job Descriptions (1.6M - sample 50K)
   - Real-world skill combinations
   - Modern job market trends
   - Extract top skills only

EXCLUDED:
- O*NET Skills.xlsx (task descriptions, not skills)
- O*NET Abilities.xlsx (not technical skills)
- O*NET Knowledge.xlsx (too generic)

EXPECTED KB V2 SIZE:
- Technical Skills: 35,000+
- Occupations: 3,000
- Relations: 129,000
- Total: 38,000 core entries + 129K relations

QUALITY METRICS:
- 100% technical skills (zero pollution)
- Aliases for fuzzy matching
- Descriptions for embeddings
- Relations for recommendations
""")

print("\n" + "="*80)
print("NEXT STEP: Run build_production_kb_v2.py")
print("="*80)
