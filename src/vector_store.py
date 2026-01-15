from typing import List, Dict
import chromadb
from chromadb.config import Settings
from openai import OpenAI
import os


class VectorStore:
    """Manages document embeddings and similarity search."""
    
    def __init__(self, collection_name: str = "tanakh_chunks"):
        """
        Initialize the vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
        """
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Initialize ChromaDB with persistent storage
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, chunks: List[Dict[str, any]]) -> None:
        """
        Add document chunks to the vector store.
        
        Args:
            chunks: List of document chunks with text and metadata
        """
        print("Generating embeddings and storing documents...")
        
        for i, chunk in enumerate(chunks):
            if i % 10 == 0:
                print(f"Processing chunk {i+1}/{len(chunks)}...")
            
            # Generate embedding
            embedding = self._get_embedding(chunk['text'])
            
            # Add to ChromaDB
            self.collection.add(
                embeddings=[embedding],
                documents=[chunk['text']],
                metadatas=[{
                    'page': chunk['page'],
                    'chunk_id': chunk['chunk_id']
                }],
                ids=[f"chunk_{chunk['chunk_id']}_page_{chunk['page']}"]
            )
        
        print(f"Added {len(chunks)} documents to vector store")
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, any]]:
        """
        Search for relevant document chunks.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant chunks with metadata
        """
        # Generate query embedding
        query_embedding = self._get_embedding(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['documents'][0])):
            formatted_results.append({
                'text': results['documents'][0][i],
                'page': results['metadatas'][0][i]['page'],
                'chunk_id': results['metadatas'][0][i]['chunk_id'],
                'distance': results['distances'][0][i] if 'distances' in results else None
            })
        print(f"Search query: {query}")
        print(f"Top result: {results['documents'][0][0][:200]}")
        return formatted_results
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        response = self.client.embeddings.create(
            input=text,
            #model="text-embedding-3-small"old solution
            model="text-embedding-3-large"
        )
        return response.data[0].embedding
    
    def is_empty(self) -> bool:
        """Check if the vector store is empty."""
        return self.collection.count() == 0