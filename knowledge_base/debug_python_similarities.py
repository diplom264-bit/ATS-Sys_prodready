"""Debug why Python has no related skills after enhanced embeddings"""
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

KB_PATH = Path("D:/ATSsys/knowledge_base/kb")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Load skills
print("Loading skills...")
skills = []
with open(KB_PATH / "knowledge_fixed.jsonl", 'r', encoding='utf-8') as f:
    for line in f:
        entry = json.loads(line)
        if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
            skills.append(entry)

# Find Python
python_idx = None
for i, s in enumerate(skills):
    if 'Python (computer programming)' in s['label']:
        python_idx = i
        print(f"\nFound Python at index {i}")
        print(f"Embedding text: {s.get('embedding_text', 'NONE')[:80]}...")
        print(f"Original text: {s.get('text', 'NONE')[:80]}...")
        break

if python_idx is None:
    print("Python not found!")
    exit()

print(f"Total skills: {len(skills)}")

# Generate embeddings
print("\nGenerating embeddings...")
texts = [s.get('embedding_text', s['label']) for s in skills]
embeddings = model.encode(texts, show_progress_bar=True)

# Check Python similarities
python_emb = embeddings[python_idx]
similarities = np.dot(embeddings, python_emb)

print(f"\n{'='*70}")
print(f"Top 15 similarities for Python (all values):")
print(f"{'='*70}")
top_indices = np.argsort(similarities)[::-1][:16]
for idx in top_indices:
    if idx != python_idx:
        print(f"  {similarities[idx]:.3f} - {skills[idx]['label'][:60]}")

print(f"\nAbove 0.55 threshold: {sum(1 for s in similarities if s >= 0.55 and s < 1.0)}")
print(f"Above 0.45 threshold: {sum(1 for s in similarities if s >= 0.45 and s < 1.0)}")
print(f"Above 0.35 threshold: {sum(1 for s in similarities if s >= 0.35 and s < 1.0)}")
