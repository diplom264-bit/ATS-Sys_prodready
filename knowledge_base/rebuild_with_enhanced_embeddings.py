"""Rebuild correlations using enhanced embeddings"""
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

KB_PATH = Path("D:/ATSsys/knowledge_base/kb")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Load fixed KB
entries = []
with open(KB_PATH / "knowledge_fixed.jsonl", 'r', encoding='utf-8') as f:
    for line in f:
        entries.append(json.loads(line))

# Separate skills
skills = [e for e in entries if e['type'] in ['skill', 'skill_onet', 'tech_skill']]
print(f"📊 Processing {len(skills)} skills...")

# Generate embeddings using enhanced texts
texts = [e.get('embedding_text', e['label']) for e in skills]
embeddings = model.encode(texts, show_progress_bar=True)

# Compute similarity matrix
print("🔢 Computing similarity matrix...")
similarity_matrix = np.dot(embeddings, embeddings.T)

# Rebuild related_skills with new similarities
print("🔗 Rebuilding correlations...")
threshold = 0.55
skill_id_to_idx = {skills[i]['id']: i for i in range(len(skills))}

for i, skill in enumerate(skills):
    similarities = similarity_matrix[i]
    related = []
    
    for j, sim in enumerate(similarities):
        if i != j and sim >= threshold:
            related.append({
                'skill': skills[j]['id'],
                'strength': float(sim)
            })
    
    # Sort by strength and take top 10
    related.sort(key=lambda x: x['strength'], reverse=True)
    skill['related_skills'] = related[:10]

# Update entries in place
for entry in entries:
    if entry['type'] in ['skill', 'skill_onet', 'tech_skill']:
        idx = skill_id_to_idx.get(entry['id'])
        if idx is not None:
            entry['related_skills'] = skills[idx]['related_skills']

# Write back
print("💾 Writing enhanced KB...")
with open(KB_PATH / "knowledge_enhanced.jsonl", 'w', encoding='utf-8') as f:
    for entry in entries:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

print(f"✅ Enhanced KB: {KB_PATH / 'knowledge_enhanced.jsonl'}")
