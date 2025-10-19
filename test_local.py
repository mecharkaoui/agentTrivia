"""
Local testing script for the City Trivia Agent
Run this before deploying to Railway to verify everything works.
"""
import os
import sys

# Check for OpenAI API key
if not os.getenv("OPENAI_API_KEY"):
    print("❌ Error: OPENAI_API_KEY environment variable not set")
    print("Set it with: export OPENAI_API_KEY=sk-your-key-here")
    sys.exit(1)

print("✅ OPENAI_API_KEY found\n")

# Test the agent module directly
print("=" * 70)
print("Testing agent.py directly...")
print("=" * 70)

from agent import get_trivia

test_cities = [
    ("Buenos Aires", True),   # Should be Spanish
    ("Tokyo", False),          # Should be English
    ("Mexico City", True),     # Should be Spanish
    ("Paris", False)           # Should be English
]

for city, expect_spanish in test_cities:
    print(f"\n🌍 Testing: {city}")
    try:
        result = get_trivia(city)
        is_spanish = result["is_latin_america"]
        
        print(f"   Region: {result['continent']}")
        print(f"   Model: {result['model_used']}")
        print(f"   Language: {result['language']}")
        print(f"   Fact: {result['trivia_fact'][:80]}...")
        
        if is_spanish == expect_spanish:
            print("   ✅ Correct routing")
        else:
            print(f"   ⚠️  Unexpected routing (expected {'Spanish' if expect_spanish else 'English'})")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

print("\n" + "=" * 70)
print("Direct agent testing complete!")
print("=" * 70)

# Test the FastAPI app
print("\n\nStarting FastAPI server test...")
print("Run in another terminal:")
print("  python main.py")
print("\nThen test with:")
print("  curl http://localhost:8000/health")
print('  curl -X POST http://localhost:8000/trivia -H "Content-Type: application/json" -d \'{"city": "Lima"}\'')
print("\nOr visit: http://localhost:8000/docs for interactive testing")
