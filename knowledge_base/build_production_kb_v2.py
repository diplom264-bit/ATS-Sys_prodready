"""
Production-Grade Knowledge Base Builder V2
Implements ideal JSONL schema with proper normalization
"""
import json
import pandas as pd
import re
from pathlib import Path
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

ROOT = Path(r"D:\ATSsys\databak_resources")
EXT_PATH = Path(r"D:\ATSsys\version_4\knowledge_base\kb_extension.jsonl")
OUT_PATH = Path(r"D:\ATSsys\knowledge_base\kb_v2")
OUT_PATH.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"

def normalize_name(name):
    """Convert to canonical snake_case"""
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')

def generate_embedding_text(entry):
    """Generate optimal text for embedding"""
    name = entry['name']
    desc = entry.get('description', '')
    aliases = entry.get('aliases', [])
    
    # Format: "Name: Description. Also known as: aliases"
    text = f"{name}"
    if desc:
        text += f": {desc}"
    if aliases:
        text += f". Also known as: {', '.join(aliases[:3])}"
    
    return text

# ============================================================================
# LOADER 1: KB Extension (Curated Technical Skills)
# ============================================================================

def load_kb_extension():
    """Load curated technical skills (421 entries)"""
    entries = []
    
    with open(EXT_PATH, 'r', encoding='utf-8') as f:
        for line in f:
            raw = json.loads(line)
            
            entry = {
                "id": raw['id'],
                "source": "KB_Extension",
                "type": "technical_skill",
                "name": raw['label'],
                "canonical_name": normalize_name(raw['label']),
                "aliases": [],
                "category": "Technical Skills",
                "sub_category": raw.get('category', 'General'),
                "description": f"{raw['label']} - Technical skill",
                "related_skills": [],
                "level": "tool",
                "embedding_text": None,
                "embedding": None
            }
            
            entry['embedding_text'] = generate_embedding_text(entry)
            entries.append(entry)
    
    return entries

# ============================================================================
# LOADER 2: O*NET Technology Skills (Pure Technical)
# ============================================================================

def load_onet_tech_skills():
    """Load O*NET Technology Skills (135 unique)"""
    p = ROOT / "Technology Skills.xlsx"
    if not p.exists():
        return []
    
    df = pd.read_excel(p, dtype=str).fillna('')
    entries = []
    seen = set()
    
    # Group by Commodity Title to get unique skills with examples
    for title in tqdm(df['Commodity Title'].unique(), desc="O*NET Tech"):
        title = title.strip()
        if not title or title.lower() in seen:
            continue
        
        seen.add(title.lower())
        
        # Get all examples for this skill
        examples = df[df['Commodity Title'] == title]['Example'].dropna().unique().tolist()
        examples = [e.strip() for e in examples if e.strip() and e.strip() != title][:5]
        
        entry = {
            "id": f"onet_tech_{len(entries):05d}",
            "source": "ONET",
            "type": "technical_skill",
            "name": title,
            "canonical_name": normalize_name(title),
            "aliases": examples,
            "category": "Technical Skills",
            "sub_category": "Technology",
            "description": f"{title} - Technology skill from O*NET database",
            "related_skills": [],
            "level": "tool",
            "embedding_text": None,
            "embedding": None
        }
        
        entry['embedding_text'] = generate_embedding_text(entry)
        entries.append(entry)
    
    return entries

# ============================================================================
# LOADER 3: ESCO Skills (Filtered for Technical)
# ============================================================================

def load_esco_skills():
    """Load ESCO skills (filtered for technical only)"""
    p = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "skills_en.csv"
    if not p.exists():
        return []
    
    df = pd.read_csv(p, dtype=str).fillna('')
    entries = []
    seen = set()
    
    # Technical skill indicators
    TECH_KEYWORDS = [
        'programming', 'software', 'database', 'cloud', 'web', 'mobile',
        'data', 'analytics', 'machine learning', 'ai', 'devops', 'security',
        'network', 'system', 'server', 'api', 'framework', 'library',
        'development', 'engineering', 'technical', 'technology', 'digital'
    ]
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc="ESCO Skills"):
        label = row.get('preferredLabel', '').strip()
        skill_type = row.get('skillType', '').lower()
        desc = row.get('description', '').strip()
        defn = row.get('definition', '').strip()
        
        if not label or label.lower() in seen:
            continue
        
        # Filter: Keep only technical skills
        label_lower = label.lower()
        desc_lower = (desc + ' ' + defn).lower()
        
        is_technical = (
            any(kw in label_lower for kw in TECH_KEYWORDS) or
            any(kw in desc_lower for kw in TECH_KEYWORDS) or
            'technical' in skill_type
        )
        
        if not is_technical:
            continue
        
        seen.add(label.lower())
        
        # Parse aliases
        alt_labels = row.get('altLabels', '')
        aliases = [a.strip() for a in re.split(r'[;\n]', alt_labels) if a.strip()][:5]
        
        entry = {
            "id": f"esco_skill_{len(entries):05d}",
            "source": "ESCO",
            "type": "skill",
            "name": label,
            "canonical_name": normalize_name(label),
            "aliases": aliases,
            "category": "Technical Skills",
            "sub_category": skill_type.title() if skill_type else "General",
            "description": desc or defn or f"{label} - Technical skill",
            "related_skills": [],
            "level": "core",
            "embedding_text": None,
            "embedding": None
        }
        
        entry['embedding_text'] = generate_embedding_text(entry)
        entries.append(entry)
    
    return entries

# ============================================================================
# LOADER 4: ESCO Occupations (Job Roles)
# ============================================================================

def load_esco_occupations():
    """Load ESCO occupations (3K entries)"""
    p = ROOT / "ESCO dataset - v1.2.0 - classification - en - csv" / "occupations_en.csv"
    if not p.exists():
        return []
    
    df = pd.read_csv(p, dtype=str).fillna('')
    entries = []
    seen = set()
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc="ESCO Occupations"):
        label = row.get('preferredLabel', '').strip()
        desc = row.get('description', '').strip()
        defn = row.get('definition', '').strip()
        
        if not label or label.lower() in seen:
            continue
        
        seen.add(label.lower())
        
        # Parse aliases
        alt_labels = row.get('altLabels', '')
        aliases = [a.strip() for a in re.split(r'[;\n]', alt_labels) if a.strip()][:5]
        
        entry = {
            "id": f"esco_occ_{len(entries):05d}",
            "source": "ESCO",
            "type": "occupation",
            "name": label,
            "canonical_name": normalize_name(label),
            "aliases": aliases,
            "category": "Occupations",
            "sub_category": row.get('code', '')[:2] if row.get('code') else "General",
            "description": desc or defn or f"{label} - Occupation",
            "essential_skills": [],
            "optional_skills": [],
            "level": "role",
            "embedding_text": None,
            "embedding": None
        }
        
        entry['embedding_text'] = generate_embedding_text(entry)
        entries.append(entry)
    
    return entries

# ============================================================================
# MAIN BUILD FUNCTION
# ============================================================================

def build_kb():
    """Build production KB with ideal schema"""
    print("="*80)
    print("BUILDING PRODUCTION KB V2")
    print("="*80)
    
    # Load all sources
    print("\n[1] Loading data sources...")
    all_entries = []
    
    print("  - KB Extension (curated)...")
    all_entries.extend(load_kb_extension())
    print(f"    Loaded: {len([e for e in all_entries if e['source'] == 'KB_Extension']):,}")
    
    print("  - O*NET Technology Skills...")
    all_entries.extend(load_onet_tech_skills())
    print(f"    Loaded: {len([e for e in all_entries if e['source'] == 'ONET']):,}")
    
    print("  - ESCO Skills (technical only)...")
    all_entries.extend(load_esco_skills())
    print(f"    Loaded: {len([e for e in all_entries if e['source'] == 'ESCO' and e['type'] == 'skill']):,}")
    
    print("  - ESCO Occupations...")
    all_entries.extend(load_esco_occupations())
    print(f"    Loaded: {len([e for e in all_entries if e['type'] == 'occupation']):,}")
    
    print(f"\nTotal entries: {len(all_entries):,}")
    
    # Deduplicate by canonical_name
    print("\n[2] Deduplicating...")
    seen = set()
    unique_entries = []
    
    for entry in all_entries:
        canonical = entry['canonical_name']
        if canonical in seen:
            continue
        seen.add(canonical)
        unique_entries.append(entry)
    
    print(f"Unique entries: {len(unique_entries):,}")
    
    # Generate embeddings
    print("\n[3] Generating embeddings...")
    try:
        import torch
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
    except:
        device = 'cpu'
    
    print(f"Device: {device}")
    model = SentenceTransformer(MODEL_NAME, device=device)
    
    texts = [e['embedding_text'] for e in unique_entries]
    embeddings = model.encode(
        texts,
        batch_size=64,
        normalize_embeddings=True,
        show_progress_bar=True,
        convert_to_numpy=True
    )
    
    # Add embeddings to entries
    for i, entry in enumerate(unique_entries):
        entry['embedding'] = embeddings[i].tolist()
    
    # Save JSONL
    print("\n[4] Saving knowledge_v2.jsonl...")
    with open(OUT_PATH / "knowledge_v2.jsonl", 'w', encoding='utf-8') as f:
        for entry in unique_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # Build FAISS index
    print("\n[5] Building FAISS index...")
    d = embeddings.shape[1]
    index = faiss.IndexFlatIP(d)
    
    try:
        if faiss.get_num_gpus() > 0:
            index = faiss.index_cpu_to_all_gpus(index)
            print("Using GPU acceleration")
    except:
        print("Using CPU")
    
    index.add(embeddings.astype('float32'))
    faiss.write_index(
        faiss.index_gpu_to_cpu(index) if faiss.get_num_gpus() > 0 else index,
        str(OUT_PATH / "knowledge_v2.index")
    )
    
    # Save metadata
    metadata = {
        "total_entries": len(unique_entries),
        "embedding_dim": d,
        "model": MODEL_NAME,
        "schema_version": "2.0",
        "sources": {
            "KB_Extension": len([e for e in unique_entries if e['source'] == 'KB_Extension']),
            "ONET": len([e for e in unique_entries if e['source'] == 'ONET']),
            "ESCO": len([e for e in unique_entries if e['source'] == 'ESCO'])
        },
        "types": {
            "technical_skill": len([e for e in unique_entries if e['type'] == 'technical_skill']),
            "skill": len([e for e in unique_entries if e['type'] == 'skill']),
            "occupation": len([e for e in unique_entries if e['type'] == 'occupation'])
        }
    }
    
    with open(OUT_PATH / "metadata_v2.json", 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    
    # Print summary
    print("\n" + "="*80)
    print("BUILD COMPLETE")
    print("="*80)
    print(f"\nTotal entries: {len(unique_entries):,}")
    print(f"Embedding dimension: {d}")
    print(f"\nBy source:")
    for source, count in metadata['sources'].items():
        print(f"  {source:20s}: {count:,}")
    print(f"\nBy type:")
    for type_name, count in metadata['types'].items():
        print(f"  {type_name:20s}: {count:,}")
    print(f"\nOutput files:")
    print(f"  - {OUT_PATH / 'knowledge_v2.jsonl'}")
    print(f"  - {OUT_PATH / 'knowledge_v2.index'}")
    print(f"  - {OUT_PATH / 'metadata_v2.json'}")

if __name__ == "__main__":
    from time import time
    t0 = time()
    build_kb()
    print(f"\nCompleted in {time()-t0:.1f}s")
