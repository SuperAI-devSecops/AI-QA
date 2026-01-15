"""
Automated conversation testing script.
"""
import os
from dotenv import load_dotenv
from src.vector_store import VectorStore
from src.qa_agent import TanakhQAAgent
from src.document_processor import DocumentProcessor

# Load environment
load_dotenv()

# Test scenarios
TEST_CONVERSATIONS = [
    {
        "name": "Abraham Journey Test",
        "questions": [
            "Who is Abraham according to the text?",
            "Where does it say he sets out on a journey?",
            "And what does God promise him there?",
            "Quote a short sentence that proves it (+ page source)",
            "Now compare the promise about making him a great nation to the promise about the land"
        ]
    },
    {
        "name": "Moses Test",
        "questions": [
            "Who is Moses?",
            "What did God tell him to do?",
            "Quote the exact words God used"
        ]
    }
]

def diagnose_chunks():
    """Check if key passages exist in chunks."""
    print("\n🔍 Diagnosing chunks...")
    processor = DocumentProcessor()
    chunks = processor.load_pdf('data/hebrew_bible.pdf')
    
    # Search for key passages
    found_lech = False
    found_moses = False
    
    for i, c in enumerate(chunks):
        if 'לך לך' in c['text']:
            print(f"✓ Found 'Lech Lecha' (Genesis 12) in chunk {i}, page {c['page']}")
            print(f"  Preview: {c['text'][:150]}...")
            found_lech = True
        
        if 'משה' in c['text'] and i < 10:  # Check early chunks
            print(f"✓ Found Moses mention in chunk {i}, page {c['page']}")
            found_moses = True
    
    if not found_lech:
        print("⚠️  'Lech Lecha' not found in chunks")
    if not found_moses:
        print("⚠️  Moses not found in early chunks")
    
    print(f"Total chunks: {len(chunks)}\n")

def run_test(agent, test_case):
    """Run a single test case."""
    print(f"\n{'='*60}")
    print(f"TEST: {test_case['name']}")
    print(f"{'='*60}\n")
    
    for i, question in enumerate(test_case['questions'], 1):
        print(f"Q{i}: {question}")
        result = agent.ask(question)
        print(f"A{i}: {result['answer']}")
        print(f"Sources: {', '.join([f"Page {s['page']}" for s in result['sources']])}")
        print()
    
    # Reset for next test
    agent.reset_conversation()

def main():
    # First diagnose chunks
    diagnose_chunks()
    
    print("Initializing agent...")
    vector_store = VectorStore()
    agent = TanakhQAAgent(vector_store)
    
    print("Running automated tests...\n")
    
    for test_case in TEST_CONVERSATIONS:
        run_test(agent, test_case)
    
    print(f"\n{'='*60}")
    print("All tests completed!")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()