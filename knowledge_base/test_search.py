"""
Test Knowledge Base Search Engine
"""
from knowledge_base_engine import KnowledgeBase

def test_search():
    print("🧪 Testing Knowledge Base Search Engine\n")
    
    # Initialize
    kb = KnowledgeBase()
    
    # Test 1: Skill search
    print("="*60)
    print("TEST 1: Skill Search - 'python programming'")
    print("="*60)
    results = kb.search("python programming", type_filter="skill", top_k=5)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['label']} (score: {r['score']:.3f}, type: {r['type']})")
    
    # Test 2: Occupation search
    print("\n" + "="*60)
    print("TEST 2: Occupation Search - 'data scientist'")
    print("="*60)
    results = kb.search("data scientist", type_filter="occupation", top_k=5)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['label']} (score: {r['score']:.3f})")
    
    # Test 3: Job description search
    print("\n" + "="*60)
    print("TEST 3: JD Search - 'machine learning engineer'")
    print("="*60)
    results = kb.search("machine learning engineer", type_filter="jd", top_k=3)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['label']} (score: {r['score']:.3f})")
    
    # Test 4: General search (no filter)
    print("\n" + "="*60)
    print("TEST 4: General Search - 'cloud computing'")
    print("="*60)
    results = kb.search("cloud computing", top_k=5)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['label']} (type: {r['type']}, score: {r['score']:.3f})")
    
    # Test 5: Batch search
    print("\n" + "="*60)
    print("TEST 5: Batch Search")
    print("="*60)
    queries = ["javascript", "project management", "sql database"]
    batch_results = kb.search_batch(queries, type_filter="skill", top_k=3)
    for query, results in zip(queries, batch_results):
        print(f"\nQuery: '{query}'")
        for r in results:
            print(f"  - {r['label']} (score: {r['score']:.3f})")
    
    # Test 6: Get by ID
    print("\n" + "="*60)
    print("TEST 6: Get by ID")
    print("="*60)
    if results:
        entry_id = results[0]['id']
        entry = kb.get_by_id(entry_id)
        print(f"ID: {entry['id']}")
        print(f"Label: {entry['label']}")
        print(f"Type: {entry['type']}")
    
    # Test 7: Extract skills from text
    print("\n" + "="*60)
    print("TEST 7: Extract Skills from Resume Text")
    print("="*60)
    resume_text = """
    Senior Software Engineer with 5 years experience in Python, JavaScript, and cloud computing.
    Expert in machine learning, data analysis, and API development. Strong problem-solving skills.
    """
    skills = kb.extract_skills(resume_text, top_k=10, threshold=0.25)
    print(f"Extracted {len(skills)} skills:")
    for s in skills[:8]:
        print(f"  - {s['label']} (score: {s['score']:.3f})")
    
    # Test 8: Stats
    print("\n" + "="*60)
    print("TEST 8: KB Statistics")
    print("="*60)
    stats = kb.get_stats()
    print(f"Total entries: {stats['total_entries']:,}")
    print(f"\nBreakdown by type:")
    for t, count in sorted(stats['types'].items(), key=lambda x: -x[1]):
        print(f"  {t}: {count:,}")
    print(f"\nRelations:")
    print(f"  Occupation-Skills: {stats['relations']['occupation_skills']:,}")
    print(f"  Related Occupations: {stats['relations']['related_occupations']:,}")
    
    print("\n" + "="*60)
    print("✅ All tests complete!")
    print("="*60)

if __name__ == "__main__":
    test_search()
