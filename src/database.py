"""
Database for chat history storage.
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional


class ChatDatabase:
    """Manages chat history in SQLite."""
    
    def __init__(self, db_path: str = "chat_history.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Create tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Chats table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
            )
        """)
        
        conn.commit()
        conn.close()
    

    def create_chat(self, title: str = "New Chat") -> int:
        """Create a new chat and return its ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO chats (title) VALUES (?)",
            (title,)
        )
        
        chat_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return chat_id

    def add_message(self, chat_id: int, role: str, content: str, sources: List[Dict] = None):
        """Add a message to a chat."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        sources_json = json.dumps(sources) if sources else None
        
        cursor.execute(
            """INSERT INTO messages (chat_id, role, content, sources) 
               VALUES (?, ?, ?, ?)""",
            (chat_id, role, content, sources_json)
        )
        
        # Update chat's updated_at
        cursor.execute(
            "UPDATE chats SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (chat_id,)
        )
        
        conn.commit()
        conn.close()
    
    def get_chats(self, limit: int = 50) -> List[Dict]:
        """Get list of chats, most recent first."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, title, created_at, updated_at 
            FROM chats 
            ORDER BY updated_at DESC 
            LIMIT ?
        """, (limit,))
        
        chats = []
        for row in cursor.fetchall():
            chats.append({
                'id': row[0],
                'title': row[1],
                'created_at': row[2],
                'updated_at': row[3]
            })
        
        conn.close()
        return chats
    
    def get_messages(self, chat_id: int) -> List[Dict]:
        """Get all messages for a chat."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT role, content, sources, created_at 
            FROM messages 
            WHERE chat_id = ? 
            ORDER BY created_at ASC
        """, (chat_id,))
        
        messages = []
        for row in cursor.fetchall():
            messages.append({
                'role': row[0],
                'content': row[1],
                'sources': json.loads(row[2]) if row[2] else None,
                'created_at': row[3]
            })
        
        conn.close()
        return messages
    
    def update_chat_title(self, chat_id: int, title: str):
        """Update chat title."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE chats SET title = ? WHERE id = ?",
            (title, chat_id)
        )
        
        conn.commit()
        conn.close()
    
    def delete_chat(self, chat_id: int):
        """Delete a chat and its messages."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
        cursor.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
        
        conn.commit()
        conn.close()
    
    def generate_title(self, first_message: str) -> str:
        """Generate a title from the first message."""
        # Simple: Take first 50 chars
        title = first_message[:50].strip()
        if len(first_message) > 50:
            title += "..."
        return title if title else "New Chat"