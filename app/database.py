"""
Database models for storing Lord Fishnu conversations
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger("bloomed-terminal.database")

DB_PATH = Path(__file__).parent.parent / "conversations.db"


def init_db():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Conversations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            title TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_public BOOLEAN DEFAULT 1,
            likes INTEGER DEFAULT 0,
            views INTEGER DEFAULT 0
        )
    """)

    # Messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id)
        )
    """)

    # Likes table (to track who liked what)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversation_likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            user_id TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(conversation_id, user_id),
            FOREIGN KEY (conversation_id) REFERENCES conversations(id)
        )
    """)

    # Create indexes for better performance
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_conversations_created_at ON conversations(created_at DESC)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_conversations_likes ON conversations(likes DESC)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id)
    """)

    conn.commit()
    conn.close()
    logger.info(f"Database initialized at {DB_PATH}")


def create_conversation(user_id: str, title: Optional[str] = None, is_public: bool = True) -> int:
    """Create a new conversation and return its ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO conversations (user_id, title, is_public) VALUES (?, ?, ?)",
        (user_id, title, is_public)
    )
    conversation_id = cursor.lastrowid

    conn.commit()
    conn.close()

    logger.info(f"Created conversation {conversation_id} for user {user_id}")
    return conversation_id


def add_message(conversation_id: int, role: str, content: str):
    """Add a message to a conversation"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
        (conversation_id, role, content)
    )

    # Update conversation timestamp
    cursor.execute(
        "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (conversation_id,)
    )

    conn.commit()
    conn.close()


def get_conversation(conversation_id: int) -> Optional[Dict]:
    """Get a conversation with all its messages"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get conversation metadata
    cursor.execute(
        "SELECT * FROM conversations WHERE id = ?",
        (conversation_id,)
    )
    conv_row = cursor.fetchone()

    if not conv_row:
        conn.close()
        return None

    # Get all messages
    cursor.execute(
        "SELECT role, content, created_at FROM messages WHERE conversation_id = ? ORDER BY id ASC",
        (conversation_id,)
    )
    messages = [dict(row) for row in cursor.fetchall()]

    conn.close()

    conversation = dict(conv_row)
    conversation["messages"] = messages

    return conversation


def increment_views(conversation_id: int):
    """Increment view count for a conversation"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE conversations SET views = views + 1 WHERE id = ?",
        (conversation_id,)
    )

    conn.commit()
    conn.close()


def toggle_like(conversation_id: int, user_id: str) -> bool:
    """Toggle like for a conversation. Returns True if liked, False if unliked"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if already liked
    cursor.execute(
        "SELECT id FROM conversation_likes WHERE conversation_id = ? AND user_id = ?",
        (conversation_id, user_id)
    )
    existing = cursor.fetchone()

    if existing:
        # Unlike
        cursor.execute(
            "DELETE FROM conversation_likes WHERE conversation_id = ? AND user_id = ?",
            (conversation_id, user_id)
        )
        cursor.execute(
            "UPDATE conversations SET likes = likes - 1 WHERE id = ?",
            (conversation_id,)
        )
        liked = False
    else:
        # Like
        cursor.execute(
            "INSERT INTO conversation_likes (conversation_id, user_id) VALUES (?, ?)",
            (conversation_id, user_id)
        )
        cursor.execute(
            "UPDATE conversations SET likes = likes + 1 WHERE id = ?",
            (conversation_id,)
        )
        liked = True

    conn.commit()
    conn.close()

    return liked


def list_conversations(
    limit: int = 50,
    offset: int = 0,
    sort_by: str = "recent",  # "recent", "popular", "views"
    user_id: Optional[str] = None,
    public_only: bool = True
) -> List[Dict]:
    """List conversations with pagination and sorting"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Build query
    query = "SELECT * FROM conversations WHERE 1=1"
    params = []

    if public_only:
        query += " AND is_public = 1"

    if user_id:
        query += " AND user_id = ?"
        params.append(user_id)

    # Sort
    if sort_by == "popular":
        query += " ORDER BY likes DESC, created_at DESC"
    elif sort_by == "views":
        query += " ORDER BY views DESC, created_at DESC"
    else:  # recent
        query += " ORDER BY updated_at DESC"

    query += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cursor.execute(query, params)
    conversations = [dict(row) for row in cursor.fetchall()]

    # Get message count for each conversation
    for conv in conversations:
        cursor.execute(
            "SELECT COUNT(*) as count FROM messages WHERE conversation_id = ?",
            (conv["id"],)
        )
        conv["message_count"] = cursor.fetchone()[0]

    conn.close()

    return conversations


def search_conversations(query: str, limit: int = 50) -> List[Dict]:
    """Search conversations by content"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    search_pattern = f"%{query}%"

    cursor.execute("""
        SELECT DISTINCT c.* FROM conversations c
        JOIN messages m ON c.id = m.conversation_id
        WHERE c.is_public = 1 AND (
            c.title LIKE ? OR
            m.content LIKE ?
        )
        ORDER BY c.likes DESC, c.updated_at DESC
        LIMIT ?
    """, (search_pattern, search_pattern, limit))

    conversations = [dict(row) for row in cursor.fetchall()]

    # Get message count for each
    for conv in conversations:
        cursor.execute(
            "SELECT COUNT(*) as count FROM messages WHERE conversation_id = ?",
            (conv["id"],)
        )
        conv["message_count"] = cursor.fetchone()[0]

    conn.close()

    return conversations


def update_conversation_title(conversation_id: int, title: str):
    """Update conversation title"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE conversations SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (title, conversation_id)
    )

    conn.commit()
    conn.close()


# Initialize database on module import
init_db()
