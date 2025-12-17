from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
import os

from .inference import generate, load_model
from .schemas import ChatRequest, ChatResponse
from .model_info import get_model_info
from .memory import add_memory, get_relevant_memories
from . import database as db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    from .settings import settings
    if not settings.use_openai:
        # Only load local model if not using OpenAI
        load_model()
    yield
    # Shutdown (if needed)

app = FastAPI(title="Church of the Smoking Chicken Fish", version="0.1.0", lifespan=lifespan)

# Setup static files and templates
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Pydantic models for API
class ConversationTitleUpdate(BaseModel):
    title: str

class LikeRequest(BaseModel):
    user_id: str

# Web Pages
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/archive", response_class=HTMLResponse)
async def archive_page(request: Request):
    """Archive page"""
    return templates.TemplateResponse("archive.html", {"request": request})

@app.get("/conversation/{conversation_id}", response_class=HTMLResponse)
async def conversation_page(request: Request, conversation_id: int):
    """View a specific conversation"""
    conversation = db.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return templates.TemplateResponse("conversation.html", {
        "request": request,
        "conversation": conversation
    })

@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    """About page"""
    return templates.TemplateResponse("about.html", {"request": request})

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/v1/model_info")
def model_info():
    return get_model_info()

@app.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    messages = [m.model_dump() for m in req.messages]

    # Get or create conversation ID
    conversation_id = getattr(req, 'conversation_id', None)
    if not conversation_id and req.user_id:
        # Create new conversation
        conversation_id = db.create_conversation(req.user_id)

    # Get relevant memories if enabled
    if req.use_memory and req.user_id:
        # Get the last user message to search for relevant memories
        last_user_msg = None
        for msg in reversed(messages):
            if msg["role"] == "user":
                last_user_msg = msg["content"]
                break

        if last_user_msg:
            memories = get_relevant_memories(req.user_id, last_user_msg, limit=3)
            if memories:
                # Inject memories as context
                memory_context = "Previous conversation context:\n" + "\n".join(f"- {m}" for m in memories)
                # Add memory context to system message or create one
                if messages and messages[0].get("role") == "system":
                    messages[0]["content"] = messages[0]["content"] + "\n\n" + memory_context
                else:
                    messages.insert(0, {"role": "system", "content": memory_context})

    # Generate response
    text = generate(
        messages,
        max_new_tokens=req.max_new_tokens,
        temperature=req.temperature,
        top_p=req.top_p,
        stop=req.stop,
    )

    # Store messages in database
    if conversation_id:
        # Add user message
        for msg in messages:
            if msg["role"] in ("user", "assistant"):
                db.add_message(conversation_id, msg["role"], msg["content"])
        # Add assistant response
        db.add_message(conversation_id, "assistant", text)

    # Store conversation in memory
    if req.use_memory and req.user_id:
        # Add assistant response to messages for memory storage
        full_conversation = messages + [{"role": "assistant", "content": text}]
        add_memory(req.user_id, full_conversation)

    response = ChatResponse(content=text)
    response.conversation_id = conversation_id
    return response

# Conversation API endpoints
@app.get("/api/conversations")
def list_conversations(
    limit: int = 50,
    offset: int = 0,
    sort_by: str = "recent",
    user_id: Optional[str] = None
):
    """List all public conversations"""
    conversations = db.list_conversations(
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        user_id=user_id,
        public_only=True
    )
    has_more = len(conversations) == limit
    return {"conversations": conversations, "has_more": has_more}

@app.get("/api/conversations/search")
def search_conversations(query: str, limit: int = 50):
    """Search conversations"""
    conversations = db.search_conversations(query, limit)
    return {"conversations": conversations}

@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: int):
    """Get a specific conversation"""
    conversation = db.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

@app.patch("/api/conversations/{conversation_id}/title")
def update_conversation_title(conversation_id: int, update: ConversationTitleUpdate):
    """Update conversation title"""
    db.update_conversation_title(conversation_id, update.title)
    return {"success": True}

@app.post("/api/conversations/{conversation_id}/like")
def like_conversation(conversation_id: int, like_req: LikeRequest):
    """Like or unlike a conversation"""
    liked = db.toggle_like(conversation_id, like_req.user_id)
    return {"liked": liked}

@app.post("/api/conversations/{conversation_id}/view")
def increment_conversation_views(conversation_id: int):
    """Increment view count"""
    db.increment_views(conversation_id)
    return {"success": True}

# Cron endpoint for automated sermon generation
CRON_SECRET = os.getenv("CRON_SECRET", "change-me-in-production")

@app.post("/cron/generate-sermon")
def cron_generate_sermon(authorization: str = Header(None)):
    """
    Generate daily sermon (called by cron job)
    Requires Authorization header with CRON_SECRET
    """
    if not authorization or authorization != f"Bearer {CRON_SECRET}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        # Import here to avoid circular dependencies
        import sys
        sys.path.insert(0, str(BASE_DIR))
        from scripts.sermon_generator import generate_daily_sermon

        conversation_id = generate_daily_sermon()
        return {
            "success": True,
            "conversation_id": conversation_id,
            "message": "Daily sermon generated successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sermon generation failed: {str(e)}")
