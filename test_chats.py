from src.database import ChatDatabase

db = ChatDatabase()
title = db.generate_title("Who is Abraham?")
print(f"Title: '{title}'")

chat_id = db.create_chat(title)
print(f"Chat ID: {chat_id}")

# Check what's in DB
conn = db._get_connection() if hasattr(db, '_get_connection') else sqlite3.connect(db.db_path)
import sqlite3
conn = sqlite3.connect('chat_history.db')
cursor = conn.cursor()
cursor.execute("SELECT id, title FROM chats WHERE id = ?", (chat_id,))
print(f"In DB: {cursor.fetchone()}")