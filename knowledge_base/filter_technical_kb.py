"""
Filter Technical Skills Only from Current KB
Creates a clean technical-only KB for production use
"""
import json
from pathlib import Path
from collections import Counter

KB_PATH = Path(r"D:\ATSsys\knowledge_base\kb")
EXT_PATH = Path(r"D:\ATSsys\version_4\knowledge_base\kb_extension.jsonl")
OUT_PATH = KB_PATH / "knowledge_tech_only.jsonl"

print("="*80)
print("FILTERING TECHNICAL SKILLS FROM KB")
print("="*80)

# Load current KB
print("\n[1] Loading current KB...")
with open(KB_PATH / "knowledge.jsonl", 'r', encoding='utf-8') as f:
    all_entries = [json.loads(line) for line in f]

print(f"Total entries: {len(all_entries):,}")

# Load KB extension (curated technical skills)
print("\n[2] Loading KB extension...")
with open(EXT_PATH, 'r', encoding='utf-8') as f:
    extension = [json.loads(line) for line in f]

print(f"Extension entries: {len(extension):,}")

# Filter criteria
print("\n[3] Applying filters...")

KEEP_TYPES = {'tech_skill', 'skill'}  # Keep these types
KEEP_CATEGORIES = {'technology', 'technical'}  # Keep these categories

# Task description indicators (O*NET pollution)
TASK_INDICATORS = [
    'manage', 'supervise', 'coordinate', 'implement', 'develop', 'create',
    'provide', 'process', 'analyse', 'analyze', 'design', 'plan', 'organize',
    'monitor', 'evaluate', 'assess', 'review', 'maintain', 'ensure', 'establish',
    'identify', 'determine', 'prepare', 'conduct', 'perform', 'execute',
    'facilitate', 'support', 'assist', 'collaborate', 'communicate', 'present'
]

def is_technical_skill(entry):
    """Determine if entry is a pure technical skill"""
    label = entry['label'].lower()
    entry_type = entry.get('type', '')
    category = entry.get('category', '').lower()
    
    # Always keep tech_skill type
    if entry_type == 'tech_skill':
        return True
    
    # Keep if category is technical/technology
    if any(cat in category for cat in KEEP_CATEGORIES):
        return True
    
    # Reject if label starts with task verb
    if any(label.startswith(verb) for verb in TASK_INDICATORS):
        return False
    
    # Reject if label is too long (likely a task description)
    if len(label.split()) > 5:
        return False
    
    # Keep if label contains tech indicators
    TECH_PATTERNS = [
        'python', 'java', 'javascript', 'sql', 'aws', 'azure', 'docker',
        'kubernetes', 'react', 'angular', 'node', 'api', 'database', 'cloud',
        '.net', 'c#', 'typescript', 'html', 'css', 'framework', 'library',
        'server', 'programming', 'software', 'web', 'mobile', 'data',
        'machine learning', 'ai', 'ml', 'devops', 'git', 'linux', 'windows'
    ]
    
    if any(pat in label for pat in TECH_PATTERNS):
        return True
    
    # Keep if it's a single-word or two-word technical term
    if len(label.split()) <= 2 and entry_type == 'skill':
        # Additional check: not a generic soft skill
        SOFT_SKILLS = [
            'communication', 'leadership', 'teamwork', 'management',
            'organization', 'planning', 'problem solving', 'critical thinking'
        ]
        if not any(soft in label for soft in SOFT_SKILLS):
            return True
    
    return False

# Filter entries
technical_skills = []
seen_labels = set()

# Add extension first (highest quality)
for entry in extension:
    label_lower = entry['label'].lower()
    if label_lower not in seen_labels:
        technical_skills.append(entry)
        seen_labels.add(label_lower)

print(f"Added {len(extension)} from extension")

# Filter and add from main KB
filtered_count = 0
for entry in all_entries:
    label_lower = entry['label'].lower()
    
    # Skip duplicates
    if label_lower in seen_labels:
        continue
    
    # Apply filter
    if is_technical_skill(entry):
        technical_skills.append(entry)
        seen_labels.add(label_lower)
        filtered_count += 1

print(f"Added {filtered_count:,} from main KB")
print(f"Total technical skills: {len(technical_skills):,}")

# Save filtered KB
print("\n[4] Saving filtered KB...")
with open(OUT_PATH, 'w', encoding='utf-8') as f:
    for entry in technical_skills:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

print(f"Saved to: {OUT_PATH}")

# Statistics
print("\n[5] Statistics:")
type_counts = Counter(e['type'] for e in technical_skills)
for t, count in type_counts.most_common():
    print(f"  {t:20s}: {count:,}")

print("\n" + "="*80)
print("FILTERING COMPLETE")
print("="*80)

print(f"""
RESULTS:
  Original KB: {len(all_entries):,} entries
  Filtered KB: {len(technical_skills):,} technical skills
  Reduction: {(1 - len(technical_skills)/len(all_entries))*100:.1f}%

NEXT STEP:
  Run: python rebuild_production_kb.py
""")
