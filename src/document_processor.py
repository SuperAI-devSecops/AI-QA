"""
Document processor for loading and chunking the Tanakh PDF.
"""
import os
from typing import List, Dict
from pypdf import PdfReader
import tiktoken


class DocumentProcessor:
    """Handles PDF loading and text chunking."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")

    def load_pdf(self, pdf_path: str) -> List[Dict[str, any]]:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        print(f"Loading PDF from {pdf_path}...")
        reader = PdfReader(pdf_path)
        
        chunks = []
        for page_num, page in enumerate(reader.pages, start=1):
            # Use layout mode for better Hebrew support
            text = page.extract_text()
            
            if text.strip():
                page_chunks = self._split_text(text, page_num)
                chunks.extend(page_chunks)
        
        print(f"Loaded {len(chunks)} chunks from {len(reader.pages)} pages")
        return chunks

    def _split_text(self, text: str, page_num: int) -> List[Dict[str, any]]:
        tokens = self.encoding.encode(text)
        chunks = []
        
        start = 0
        while start < len(tokens):
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunks.append({
                'text': chunk_text,
                'page': page_num,
                'chunk_id': len(chunks)
            })
            
            start += self.chunk_size - self.chunk_overlap
        
        return chunks