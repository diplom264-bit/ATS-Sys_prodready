"""
Validate Knowledge Base Build
Checks integrity and structure of built KB files
"""
import json
from pathlib import Path

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb")

def validate():
    print("🔍 Validating Knowledge Base...\n")
    
    # Check files exist
    files = {
        "knowledge.jsonl": KB_PATH / "knowledge.jsonl",
        "knowledge.index": KB_PATH / "knowledge.index",
        "relations.json": KB_PATH / "relations.json",
        "metadata.json": KB_PATH / "metadata.json"
    }
    
    print("1️⃣ Checking files...")
    for name, path in files.items():
        if path.exists():
            size = path.stat().st_size / (1024*1024)
            print(f"  ✅ {name} ({size:.1f} MB)")
        else:
            print(f"  ❌ {name} - NOT FOUND")
            return
    
    # Validate metadata
    print("\n2️⃣ Validating metadata...")
    with open(files["metadata.json"], "r", encoding="utf-8") as f:
        meta = json.load(f)
    print(f"  Total entries: {meta['total_entries']:,}")
    print(f"  Embedding dim: {meta['embedding_dim']}")
    print(f"  Model: {meta['model']}")
    print(f"  GPU used: {meta['gpu_used']}")
    print(f"\n  Types breakdown:")
    for t, count in meta['types'].items():
        print(f"    {t}: {count:,}")
    print(f"\n  Relations:")
    print(f"    Occupation-Skills: {meta['relations']['occupation_skills']:,}")
    print(f"    Related Occupations: {meta['relations']['related_occupations']:,}")
    
    # Sample entries
    print("\n3️⃣ Sampling entries...")
    with open(files["knowledge.jsonl"], "r", encoding="utf-8") as f:
        lines = [json.loads(line) for i, line in enumerate(f) if i < 3]
    
    for i, entry in enumerate(lines, 1):
        print(f"\n  Entry {i}:")
        print(f"    ID: {entry['id']}")
        print(f"    Label: {entry['label']}")
        print(f"    Type: {entry['type']}")
        print(f"    Embedding dim: {len(entry['embedding'])}")
        print(f"    Has meta: {'meta' in entry}")
    
    # Validate relations
    print("\n4️⃣ Validating relations...")
    with open(files["relations.json"], "r", encoding="utf-8") as f:
        relations = json.load(f)
    print(f"  Occupation-Skill links: {len(relations['occupation_skills']):,}")
    print(f"  Related Occupation links: {len(relations['related_occupations']):,}")
    
    if relations['occupation_skills']:
        sample = relations['occupation_skills'][0]
        print(f"\n  Sample occupation-skill link:")
        print(f"    Relation type: {sample['relation_type']}")
        print(f"    Skill type: {sample['skill_type']}")
    
    print("\n" + "="*60)
    print("✅ Knowledge Base validation complete!")
    print("="*60)

if __name__ == "__main__":
    validate()
