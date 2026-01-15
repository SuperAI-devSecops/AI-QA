from dotenv import load_dotenv
load_dotenv()

from src.vector_store import VectorStore
from src.document_processor import DocumentProcessor

vector_store = VectorStore()
count = vector_store.collection.count()

print(f"Current: {count}/5607")

if count < 5607:
    print("Resuming...")
    processor = DocumentProcessor()
    all_chunks = processor.load_pdf('data/hebrew_bible.pdf')
    
    # Add only missing chunks
    missing_chunks = all_chunks[count:]
    print(f"Adding {len(missing_chunks)} missing chunks...")
    vector_store.add_documents(missing_chunks)
    
    print(f"Done! Total: {vector_store.collection.count()}")
else:
    print("✅ Complete!")