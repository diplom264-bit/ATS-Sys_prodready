"""
Column Inspector for Knowledge Base Data Sources
Inspects all CSV and Excel files to determine column structure
"""
import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\ATSsys\databak_resources")

def inspect_csv(filepath, name):
    print(f"\n{'='*60}")
    print(f"📄 {name}")
    print(f"{'='*60}")
    try:
        df = pd.read_csv(filepath, nrows=2)
        print(f"Columns ({len(df.columns)}):")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col}")
        print(f"\nSample row 1:")
        if len(df) > 0:
            for col in df.columns[:5]:  # Show first 5 columns
                val = str(df.iloc[0][col])[:80]
                print(f"  {col}: {val}")
        print(f"\nTotal rows: {len(pd.read_csv(filepath))}")
    except Exception as e:
        print(f"❌ Error: {e}")

def inspect_excel(filepath, name):
    print(f"\n{'='*60}")
    print(f"📊 {name}")
    print(f"{'='*60}")
    try:
        df = pd.read_excel(filepath, nrows=5)
        print(f"Columns ({len(df.columns)}):")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col}")
        print(f"\nFirst 3 values:")
        for i in range(min(3, len(df))):
            val = str(df.iloc[i, 0])[:80]
            print(f"  {i+1}. {val}")
        print(f"\nTotal rows: {len(pd.read_excel(filepath))}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔍 KNOWLEDGE BASE DATA INSPECTION")
    print("="*60)
    
    # ESCO Skills
    esco_path = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv"
    inspect_csv(esco_path / "skills_en.csv", "ESCO Skills")
    inspect_csv(esco_path / "occupations_en.csv", "ESCO Occupations")
    inspect_csv(esco_path / "occupationSkillRelations_en.csv", "ESCO Occupation-Skill Relations")
    
    # Job Descriptions
    inspect_csv(ROOT / "job_descriptions.csv", "Job Descriptions")
    
    # Excel Files
    inspect_excel(ROOT / "Skills.xlsx", "Skills")
    inspect_excel(ROOT / "Technology Skills.xlsx", "Technology Skills")
    inspect_excel(ROOT / "Abilities.xlsx", "Abilities")
    inspect_excel(ROOT / "Knowledge.xlsx", "Knowledge")
    inspect_excel(ROOT / "Education, Training, and Experience.xlsx", "Education/Training/Experience")
    inspect_excel(ROOT / "Related Occupations.xlsx", "Related Occupations")
    
    print(f"\n{'='*60}")
    print("✅ Inspection complete!")
    print("="*60)
