from typing import List, Dict, Optional
from openai import OpenAI
import os


class TanakhQAAgent:
    """Conversational Q&A agent for the Tanakh."""
    
    def __init__(self, vector_store):
        """
        Initialize the Q&A agent.
        
        Args:
            vector_store: VectorStore instance for document retrieval
        """
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.vector_store = vector_store
        self.conversation_history: List[Dict[str, str]] = []
        self.translation_cache = {}
        # System prompt
        self.system_prompt = """You are a knowledgeable assistant specializing in the Tanakh (Hebrew Bible). 

CRITICAL RULES:
1. Answer ONLY based on the provided context from the Tanakh text
2. If the context doesn't contain enough information, explicitly say "I did not find supporting evidence in the provided text"
3. NEVER invent quotes, verses, or sources
4. Always cite the page number when quoting text
5. Maintain conversation context and understand references to previous messages
6. When asked "who is he/she" or similar, refer back to the conversation context

Format for citations:
- When quoting: "Quote text here" (Page X)
- When referencing: According to the text on Page X...

If you cannot find relevant information, suggest clarifying questions or alternative directions."""

    def ask(self, question: str, n_context_chunks: int = 10) -> Dict[str, any]:
        """
        Process a question and generate an answer.
        
        Args:
            question: User's question
            n_context_chunks: Number of context chunks to retrieve
            
        Returns:
            Dictionary containing answer and sources
        """
        # Translate question to Hebrew for better search
        hebrew_query = self._translate_to_hebrew(question)
        # Search with Hebrew query
        relevant_chunks = self.vector_store.search(hebrew_query, n_results=n_context_chunks)
        # Retrieve relevant context before my last edit to do everything in hebru
        #relevant_chunks = self.vector_store.search(question, n_results=n_context_chunks)
        
        # Build context string
        context = self._build_context(relevant_chunks)
        
        # Build conversation messages
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add conversation history (last 10 messages to avoid token limit)
        messages.extend(self.conversation_history[-10:])
        
        # Add current question with context
        # Add context as system message
        messages.append({"role": "system", "content": f"Context from the Tanakh:\n{context}"})

        # Add just the question
        messages.append({"role": "user", "content": question})
        
        # Get response from OpenAI
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,  # Lower temperature for more factual responses
            max_tokens=1000
        )
        
        answer = response.choices[0].message.content
        
        # Update conversation history
        self.conversation_history.append({"role": "user", "content": question})
        self.conversation_history.append({"role": "assistant", "content": answer})
        
        return {
            'answer': answer,
            'sources': relevant_chunks,
            'context_used': context
        }
    
    def _build_context(self, chunks: List[Dict[str, any]]) -> str:
        """
        Build context string from retrieved chunks.
        
        Args:
            chunks: List of relevant document chunks
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Source {i} - Page {chunk['page']}]\n{chunk['text']}\n")
        
        return "\n".join(context_parts)
    def reset_conversation(self) -> None:
        """Reset the conversation history."""
        self.conversation_history = []
        print("Conversation history cleared")

    def _translate_to_hebrew(self, question: str) -> str:
        if question in self.translation_cache:
            return self.translation_cache[question]
    
        # Expand pronouns using conversation history
        expanded = self._expand_pronouns(question)
    
        # Then translate expanded question
        response = self.client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Translate to Hebrew. Return ONLY Hebrew translation."},
            {"role": "user", "content": expanded}
        ],
        temperature=0
        )
    
        hebrew_text = response.choices[0].message.content.strip()
        self.translation_cache[question] = hebrew_text
        return hebrew_text

    def _expand_pronouns(self, question: str) -> str:
        if len(self.conversation_history) < 2:
            return question
        
        # Get last 4 messages as context
        context = "\n".join([m['content'] for m in self.conversation_history[-4:]])
        
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Expand pronouns (he/she/it/there/this) in the question using context. Return ONLY the expanded question."},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
            ],
            temperature=0
        )
        
        return response.choices[0].message.content.strip()
    
    def get_conversation_summary(self) -> List[Dict[str, str]]:
        """
        Get a summary of the conversation.
        
        Returns:
            List of conversation turns
        """
        summary = []
        for i in range(0, len(self.conversation_history), 2):
            if i + 1 < len(self.conversation_history):
                summary.append({
                    'question': self.conversation_history[i]['content'],
                    'answer': self.conversation_history[i + 1]['content']
                })
        return summary