from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from app.database import Database
from app.graph.conversation_graph import ConversationGraph
from app.config import Settings
from app.models.chat_history import ChatHistory
import os

# Initialize database and graph
db = Database(Settings.DATABASE_PATH)
db.create_tables()
conversation_graph = ConversationGraph(db)

router = APIRouter(prefix="/chat", tags=["chat"])

def get_db_session():
    session = db.get_session()
    try:
        yield session
    finally:
        session.close()

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    follow_up: Optional[str] = None
    is_astrology: bool

class ChatHistoryItem(BaseModel):
    role: str
    message: str
    timestamp: str

class ChatHistoryResponse(BaseModel):
    history: List[ChatHistoryItem]
    total_messages: int

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint for astrology consultation"""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        if not request.user_id.strip():
            raise HTTPException(status_code=400, detail="User ID cannot be empty")
        
        # Run the conversation graph
        result = conversation_graph.run(
            user_id=request.user_id,
            user_message=request.message
        )
        
        return ChatResponse(
            response=result["response"],
            follow_up=result["follow_up"] if result["follow_up"] else None,
            is_astrology=result["is_astrology"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/history/{user_id}", response_model=ChatHistoryResponse)
async def get_chat_history(user_id: str, limit: int = 50, session: Session = Depends(get_db_session)):
    """Get chat history for a specific user"""
    try:
        # Get chat history from database
        history = session.query(ChatHistory).filter(
            ChatHistory.user_id == user_id
        ).order_by(ChatHistory.timestamp.desc()).limit(limit).all()
        
        # Convert to response format
        history_items = []
        for chat in reversed(history):  # Show in chronological order
            history_items.append(ChatHistoryItem(
                role=chat.role,
                message=chat.message,
                timestamp=chat.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            ))
        
        return ChatHistoryResponse(
            history=history_items,
            total_messages=len(history_items)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "astrology-chatbot"}
