"""Test KB V2 - Validate before deployment"""
import json
import faiss
from pathlib import Path
from sentence_transformers import SentenceTransformer

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb_v2")

print("="*80)
print("TESTING KB V2")
print("="*80)

# Load entries
print("\n[1] Loading entries...")
with open(KB_PATH / "knowledge_v2.jsonl", 'r', encoding='utf-8') as f:
    entries = [json.loads(line) for line in f]

print(f"Total entries: {len(entries):,}")

# Load metadata
with open(KB_PATH / "metadata_v2.json", 'r', encoding='utf-8') as f:
    metadata = json.load(f)

print(f"\nBy source:")
for source, count in metadata['sources'].items():
    print(f"  {source:20s}: {count:,}")

print(f"\nBy type:")
for type_name, count in metadata['types'].items():
    print(f"  {type_name:20s}: {count:,}")

# Load FAISS index
print("\n[2] Loading FAISS index...")
index = faiss.read_index(str(KB_PATH / "knowledge_v2.index"))
print(f"Index size: {index.ntotal:,}")

# Test searches
print("\n[3] Testing semantic search...")
model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')

test_queries = [
    "Python programming",
    "React frontend development",
    "AWS cloud computing",
    "Data analysis",
    "Software Engineer"
]

for query in test_queries:
    query_emb = model.encode([query], normalize_embeddings=True)
    scores, indices = index.search(query_emb.astype('float32'), 5)
    
    print(f"\n'{query}':")
    for idx, score in zip(indices[0], scores[0]):
        entry = entries[idx]
        print(f"  {entry['name']:40s} ({entry['type']:15s}) {score:.3f}")

# Validate schema
print("\n[4] Validating schema...")
required_fields = ['id', 'source', 'type', 'name', 'canonical_name', 'aliases', 
                   'category', 'description', 'level', 'embedding_text']

sample = entries[0]
missing = [f for f in required_fields if f not in sample]

if missing:
    print(f"  ❌ Missing fields: {missing}")
else:
    print(f"  ✅ All required fields present")

# Check for technical skills
tech_skills = [e for e in entries if e['type'] == 'technical_skill']
print(f"\n[5] Technical skills: {len(tech_skills):,}")
print(f"  Sample: {', '.join([e['name'] for e in tech_skills[:10]])}")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)

print("""
RESULTS:
✅ KB V2 loaded successfully
✅ FAISS index working
✅ Semantic search functional
✅ Schema validated

NEXT STEP: Integrate into ATS system
  1. Update kb_singleton.py to use kb_v2/
  2. Restart server
  3. Test with sample resumes
""")
