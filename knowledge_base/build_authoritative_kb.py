"""
Authoritative Knowledge Base Builder
Builds GPU-aware FAISS-indexed KB from ESCO, O*NET, and Job Description data
"""
import os, json, pandas as pd, numpy as np, faiss, re
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from time import time
import warnings
warnings.filterwarnings('ignore')

ROOT = Path(r"D:\ATSsys\databak_resources")
OUT = Path(r"D:\ATSsys\knowledge_base\kb")
OUT.mkdir(parents=True, exist_ok=True)
MODEL_NAME = "all-MiniLM-L6-v2"

def clean_text(t):
    """Clean and normalize text"""
    return re.sub(r'\s+', ' ', str(t)).strip() if pd.notna(t) else ''

def load_esco_skills():
    """Load ESCO skills (13,939 entries)"""
    p = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "skills_en.csv"
    if not p.exists(): return []
    df = pd.read_csv(p, dtype=str).fillna('')
    out = []
    for _, r in tqdm(df.iterrows(), total=len(df), desc="ESCO Skills"):
        label = clean_text(r['preferredLabel'])
        if not label: continue
        uri = r.get('conceptUri', '')
        skill_id = uri.split('/')[-1] if uri else label.lower().replace(' ', '_')
        alts = [clean_text(a) for a in re.split(r'[;\n]', r.get('altLabels', '')) if clean_text(a)]
        defn = clean_text(r.get('definition', ''))
        desc = clean_text(r.get('description', ''))
        text = f"{label}. {defn} {desc} {' '.join(alts[:3])}"
        out.append({
            "id": f"skill:{skill_id}",
            "label": label,
            "type": "skill",
            "category": r.get('skillType', 'ESCO'),
            "alt_labels": alts,
            "text": text,
            "meta": {"source": "skills_en.csv", "uri": uri}
        })
    return out

def load_esco_occupations():
    """Load ESCO occupations (3,039 entries)"""
    p = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "occupations_en.csv"
    if not p.exists(): return []
    df = pd.read_csv(p, dtype=str).fillna('')
    out = []
    for _, r in tqdm(df.iterrows(), total=len(df), desc="ESCO Occupations"):
        label = clean_text(r['preferredLabel'])
        if not label: continue
        uri = r.get('conceptUri', '')
        occ_id = uri.split('/')[-1] if uri else label.lower().replace(' ', '_')
        alts = [clean_text(a) for a in re.split(r'[;\n]', r.get('altLabels', '')) if clean_text(a)]
        defn = clean_text(r.get('definition', ''))
        desc = clean_text(r.get('description', ''))
        text = f"{label}. {defn} {desc} {' '.join(alts[:3])}"
        out.append({
            "id": f"occ:{occ_id}",
            "label": label,
            "type": "occupation",
            "category": "ESCO occupation",
            "alt_labels": alts,
            "text": text,
            "meta": {"source": "occupations_en.csv", "code": r.get('code', ''), "uri": uri}
        })
    return out

def load_job_descriptions():
    """Load job descriptions (1.6M entries - sample 50k)"""
    p = ROOT / "job_descriptions.csv"
    if not p.exists(): return []
    df = pd.read_csv(p, dtype=str, nrows=50000).fillna('')
    out = []
    for i, r in tqdm(df.iterrows(), total=len(df), desc="Job Descriptions"):
        title = clean_text(r.get('Job Title', ''))
        desc = clean_text(r.get('Job Description', ''))
        skills = clean_text(r.get('skills', ''))
        resp = clean_text(r.get('Responsibilities', ''))
        text = f"{title}. {desc[:500]} {resp[:300]}"
        if not title: continue
        jd_id = r.get('Job Id', str(i))
        out.append({
            "id": f"jd:{jd_id}",
            "label": title,
            "type": "jd",
            "category": "job_description",
            "alt_labels": [],
            "text": text,
            "meta": {
                "source": "job_descriptions.csv",
                "experience": clean_text(r.get('Experience', '')),
                "skills": skills,
                "location": clean_text(r.get('location', ''))
            }
        })
    return out

def load_onet_skills():
    """Load O*NET Skills (62,580 entries)"""
    p = ROOT / "Skills.xlsx"
    if not p.exists(): return []
    df = pd.read_excel(p, dtype=str).fillna('')
    out = []
    seen = set()
    for _, r in tqdm(df.iterrows(), total=len(df), desc="O*NET Skills"):
        skill = clean_text(r.get('Element Name', ''))
        if not skill or skill in seen: continue
        seen.add(skill)
        out.append({
            "id": f"skill_onet:{skill.lower().replace(' ', '_')}",
            "label": skill,
            "type": "skill_onet",
            "category": "O*NET skill",
            "alt_labels": [],
            "text": skill,
            "meta": {
                "source": "Skills.xlsx",
                "scale": r.get('Scale Name', ''),
                "value": r.get('Data Value', '')
            }
        })
    return out

def load_onet_tech_skills():
    """Load O*NET Technology Skills (32,681 entries)"""
    p = ROOT / "Technology Skills.xlsx"
    if not p.exists(): return []
    df = pd.read_excel(p, dtype=str).fillna('')
    out = []
    seen = set()
    for _, r in tqdm(df.iterrows(), total=len(df), desc="Tech Skills"):
        title = clean_text(r.get('Commodity Title', ''))
        example = clean_text(r.get('Example', ''))
        if not title or title in seen: continue
        seen.add(title)
        text = f"{title}. {example}"
        out.append({
            "id": f"tech_skill:{title.lower().replace(' ', '_')}",
            "label": title,
            "type": "tech_skill",
            "category": "technology",
            "alt_labels": [example] if example else [],
            "text": text,
            "meta": {"source": "Technology Skills.xlsx"}
        })
    return out

def load_onet_abilities():
    """Load O*NET Abilities (92,976 entries)"""
    p = ROOT / "Abilities.xlsx"
    if not p.exists(): return []
    df = pd.read_excel(p, dtype=str).fillna('')
    out = []
    seen = set()
    for _, r in tqdm(df.iterrows(), total=len(df), desc="Abilities"):
        ability = clean_text(r.get('Element Name', ''))
        if not ability or ability in seen: continue
        seen.add(ability)
        out.append({
            "id": f"ability:{ability.lower().replace(' ', '_')}",
            "label": ability,
            "type": "ability",
            "category": "ability",
            "alt_labels": [],
            "text": ability,
            "meta": {"source": "Abilities.xlsx"}
        })
    return out

def load_onet_knowledge():
    """Load O*NET Knowledge (59,004 entries)"""
    p = ROOT / "Knowledge.xlsx"
    if not p.exists(): return []
    df = pd.read_excel(p, dtype=str).fillna('')
    out = []
    seen = set()
    for _, r in tqdm(df.iterrows(), total=len(df), desc="Knowledge"):
        knowledge = clean_text(r.get('Element Name', ''))
        if not knowledge or knowledge in seen: continue
        seen.add(knowledge)
        out.append({
            "id": f"knowledge:{knowledge.lower().replace(' ', '_')}",
            "label": knowledge,
            "type": "knowledge",
            "category": "knowledge",
            "alt_labels": [],
            "text": knowledge,
            "meta": {"source": "Knowledge.xlsx"}
        })
    return out

def load_onet_education():
    """Load O*NET Education/Training/Experience"""
    p = ROOT / "Education, Training, and Experience.xlsx"
    if not p.exists(): return []
    df = pd.read_excel(p, dtype=str).fillna('')
    out = []
    seen = set()
    for _, r in tqdm(df.iterrows(), total=len(df), desc="Education"):
        elem = clean_text(r.get('Element Name', ''))
        if not elem or elem in seen: continue
        seen.add(elem)
        cat = clean_text(r.get('Category', ''))
        text = f"{elem}. {cat}"
        out.append({
            "id": f"education:{elem.lower().replace(' ', '_')}",
            "label": elem,
            "type": "education",
            "category": "education",
            "alt_labels": [],
            "text": text,
            "meta": {"source": "Education, Training, and Experience.xlsx", "category": cat}
        })
    return out

def load_relations():
    """Load occupation-skill and related occupation relations"""
    relations = {"occupation_skills": [], "related_occupations": []}
    
    # ESCO Occupation-Skill Relations
    p1 = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "occupationSkillRelations_en.csv"
    if p1.exists():
        df = pd.read_csv(p1, dtype=str).fillna('')
        for _, r in tqdm(df.iterrows(), total=len(df), desc="Occ-Skill Relations"):
            occ_uri = r.get('occupationUri', '')
            skill_uri = r.get('skillUri', '')
            rel_type = r.get('relationType', '')
            if occ_uri and skill_uri:
                relations["occupation_skills"].append({
                    "occupation_uri": occ_uri,
                    "skill_uri": skill_uri,
                    "relation_type": rel_type,
                    "skill_type": r.get('skillType', '')
                })
    
    # Related Occupations
    p2 = ROOT / "Related Occupations.xlsx"
    if p2.exists():
        df = pd.read_excel(p2, dtype=str).fillna('')
        for _, r in tqdm(df.iterrows(), total=len(df), desc="Related Occupations"):
            title = clean_text(r.get('Title', ''))
            related = clean_text(r.get('Related Title', ''))
            tier = r.get('Relatedness Tier', '')
            if title and related:
                relations["related_occupations"].append({
                    "title": title,
                    "related_title": related,
                    "relatedness_tier": tier
                })
    
    return relations

def build_kb():
    """Main KB builder"""
    print("🚀 Starting Knowledge Base Build...")
    print(f"Output: {OUT}")
    
    # Load model
    print(f"\n📦 Loading model: {MODEL_NAME}")
    try:
        import torch
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Device: {device}")
    except:
        device = 'cpu'
    model = SentenceTransformer(MODEL_NAME, device=device)
    
    # Load all data sources
    print("\n📚 Loading data sources...")
    entries = []
    entries += load_esco_skills()
    entries += load_esco_occupations()
    entries += load_job_descriptions()
    entries += load_onet_skills()
    entries += load_onet_tech_skills()
    entries += load_onet_abilities()
    entries += load_onet_knowledge()
    entries += load_onet_education()
    
    # Load relations
    print("\n🔗 Loading relations...")
    relations = load_relations()
    
    print(f"\n✅ Loaded {len(entries)} total entries")
    
    # Deduplicate by label
    print("\n🔄 Deduplicating...")
    seen = set()
    unique = []
    for e in entries:
        k = e['label'].lower()
        if k in seen: continue
        seen.add(k)
        unique.append(e)
    print(f"✅ {len(unique)} unique entries after deduplication")
    
    # Generate embeddings
    print("\n🧮 Generating embeddings...")
    texts = [e['text'] for e in unique]
    embs = model.encode(texts, batch_size=64, normalize_embeddings=True, 
                       show_progress_bar=True, convert_to_numpy=True)
    
    # Add embeddings to entries
    for i, e in enumerate(unique):
        e['embedding'] = embs[i].astype(float).tolist()
    
    # Save JSONL
    print("\n💾 Saving knowledge.jsonl...")
    with open(OUT / "knowledge.jsonl", "w", encoding="utf-8") as f:
        for e in unique:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    
    # Save relations
    print("💾 Saving relations.json...")
    with open(OUT / "relations.json", "w", encoding="utf-8") as f:
        json.dump(relations, f, indent=2, ensure_ascii=False)
    
    # Build FAISS index
    print("\n🔍 Building FAISS index...")
    d = embs.shape[1]
    index = faiss.IndexFlatIP(d)
    
    # Check GPU availability
    use_gpu = False
    try:
        if faiss.get_num_gpus() > 0:
            index = faiss.index_cpu_to_all_gpus(index)
            use_gpu = True
            print("✅ Using GPU acceleration")
    except:
        print("ℹ️ Using CPU (GPU not available)")
    
    index.add(embs.astype('float32'))
    faiss.write_index(faiss.index_gpu_to_cpu(index) if use_gpu else index, 
                     str(OUT / "knowledge.index"))
    
    # Save metadata
    metadata = {
        "total_entries": len(unique),
        "embedding_dim": d,
        "model": MODEL_NAME,
        "gpu_used": use_gpu,
        "types": {t: sum(1 for e in unique if e['type'] == t) 
                 for t in set(e['type'] for e in unique)},
        "relations": {
            "occupation_skills": len(relations["occupation_skills"]),
            "related_occupations": len(relations["related_occupations"])
        }
    }
    with open(OUT / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n{'='*60}")
    print("✅ Knowledge Base Build Complete!")
    print(f"{'='*60}")
    print(f"Total entries: {len(unique)}")
    print(f"Embedding dimension: {d}")
    print(f"GPU acceleration: {use_gpu}")
    print(f"\nBreakdown by type:")
    for t, count in metadata['types'].items():
        print(f"  {t}: {count:,}")
    print(f"\nRelations:")
    print(f"  Occupation-Skill: {len(relations['occupation_skills']):,}")
    print(f"  Related Occupations: {len(relations['related_occupations']):,}")
    print(f"\nOutput files:")
    print(f"  - {OUT / 'knowledge.jsonl'}")
    print(f"  - {OUT / 'knowledge.index'}")
    print(f"  - {OUT / 'relations.json'}")
    print(f"  - {OUT / 'metadata.json'}")

if __name__ == "__main__":
    t0 = time()
    build_kb()
    print(f"\n⏱️  KB built in {time()-t0:.2f}s")
