"""
Test to check if Hebrew text extraction is working properly.
"""
from src.document_processor import DocumentProcessor

processor = DocumentProcessor()
chunks = processor.load_pdf('data/hebrew_bible.pdf')

print(f"\nTotal chunks: {len(chunks)}\n")

# Check first 5 chunks
for i in range(5):
    print(f"{'='*60}")
    print(f"Chunk {i} - Page {chunks[i]['page']}")
    print(f"{'='*60}")
    print(chunks[i]['text'][:400])  # First 400 chars
    print("\n")

# Check a chunk from middle
middle = len(chunks) // 2
print(f"{'='*60}")
print(f"Middle Chunk {middle} - Page {chunks[middle]['page']}")
print(f"{'='*60}")
print(chunks[middle]['text'][:400])
print("\n")

# Check if Hebrew characters present
hebrew_found = any('א' <= c <= 'ת' for c in chunks[0]['text'])
print(f"Hebrew characters detected: {hebrew_found}")