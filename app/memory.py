"""
Memory management using Mem0
"""
import logging
from typing import List, Dict, Optional
from mem0 import MemoryClient

from .settings import settings

logger = logging.getLogger("bloomed-terminal.memory")

_MEMORY_CLIENT = None

def get_memory_client() -> Optional[MemoryClient]:
    """
    Get or initialize the Mem0 client
    """
    global _MEMORY_CLIENT

    if not settings.mem0_api_key:
        logger.warning("Mem0 API key not configured. Memory features disabled.")
        return None

    if _MEMORY_CLIENT is None:
        try:
            _MEMORY_CLIENT = MemoryClient(api_key=settings.mem0_api_key)
            logger.info("Mem0 client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Mem0 client: {e}")
            return None

    return _MEMORY_CLIENT

def add_memory(user_id: str, messages: List[Dict[str, str]]) -> None:
    """
    Add conversation to memory
    """
    client = get_memory_client()
    if not client:
        return

    try:
        # Extract the last user message and assistant response
        user_msg = None
        assistant_msg = None

        for msg in reversed(messages):
            if msg["role"] == "assistant" and not assistant_msg:
                assistant_msg = msg["content"]
            elif msg["role"] == "user" and not user_msg:
                user_msg = msg["content"]

            if user_msg and assistant_msg:
                break

        if user_msg:
            # Add to Mem0
            client.add(
                messages=[{"role": "user", "content": user_msg}],
                user_id=user_id
            )
            logger.debug(f"Added memory for user {user_id}")
    except Exception as e:
        logger.error(f"Error adding memory: {e}")

def get_relevant_memories(user_id: str, query: str, limit: int = 5) -> List[str]:
    """
    Get relevant memories for a query
    """
    client = get_memory_client()
    if not client:
        return []

    try:
        memories = client.search(query=query, user_id=user_id, limit=limit)
        return [m.get("memory", "") for m in memories.get("results", [])]
    except Exception as e:
        logger.error(f"Error retrieving memories: {e}")
        return []

def get_all_memories(user_id: str) -> List[Dict]:
    """
    Get all memories for a user
    """
    client = get_memory_client()
    if not client:
        return []

    try:
        result = client.get_all(user_id=user_id)
        return result.get("results", [])
    except Exception as e:
        logger.error(f"Error retrieving all memories: {e}")
        return []
