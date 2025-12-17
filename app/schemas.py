from pydantic import BaseModel, Field
from typing import List, Optional

class Message(BaseModel):
    role: str = Field(description='"system" | "user" | "assistant"')
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    user_id: Optional[str] = "default_user"
    conversation_id: Optional[int] = None
    max_new_tokens: Optional[int] = None
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    stop: Optional[List[str]] = None
    use_memory: Optional[bool] = True

class ChatResponse(BaseModel):
    content: str
    conversation_id: Optional[int] = None
