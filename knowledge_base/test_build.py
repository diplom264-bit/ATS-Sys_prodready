"""
Quick test to verify KB builder dependencies and data access
"""
from pathlib import Path

print("🧪 Testing KB Builder Setup...\n")

# Test 1: Check dependencies
print("1️⃣ Checking dependencies...")
try:
    import pandas as pd
    print("  ✅ pandas")
except:
    print("  ❌ pandas - run: pip install pandas")

try:
    import openpyxl
    print("  ✅ openpyxl")
except:
    print("  ❌ openpyxl - run: pip install openpyxl")

try:
    import sentence_transformers
    print("  ✅ sentence-transformers")
except:
    print("  ❌ sentence-transformers - run: pip install sentence-transformers")

try:
    import faiss
    print("  ✅ faiss")
except:
    print("  ❌ faiss - run: pip install faiss-cpu")

try:
    import torch
    print(f"  ✅ torch (GPU: {torch.cuda.is_available()})")
except:
    print("  ❌ torch - run: pip install torch")

# Test 2: Check data files
print("\n2️⃣ Checking data files...")
ROOT = Path(r"D:\ATSsys\databak_resources")
files = [
    "ESCO dataset - v1.2.0 - classification - en - csv/skills_en.csv",
    "ESCO dataset - v1.2.0 - classification - en - csv/occupations_en.csv",
    "job_descriptions.csv",
    "Skills.xlsx",
    "Technology Skills.xlsx",
    "Abilities.xlsx",
    "Knowledge.xlsx"
]

for f in files:
    p = ROOT / f
    if p.exists():
        print(f"  ✅ {f}")
    else:
        print(f"  ❌ {f}")

# Test 3: Check output directory
print("\n3️⃣ Checking output directory...")
OUT = Path(r"D:\ATSsys\knowledge_base\kb\outputs")
if OUT.exists():
    print(f"  ✅ {OUT}")
else:
    print(f"  ❌ {OUT} - will be created during build")

print("\n" + "="*60)
print("✅ Setup test complete!")
print("="*60)
print("\nTo build KB, run:")
print("  python build_authoritative_kb.py")
