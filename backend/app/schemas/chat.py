from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class MessageBase(BaseModel):
    """Base message schema"""
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str


class MessageCreate(MessageBase):
    """Schema for creating a message"""
    conversation_id: Optional[int] = None


class MessageResponse(MessageBase):
    """Schema for message response"""
    id: int
    conversation_id: int
    message_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    """Base conversation schema"""
    title: Optional[str] = "New Conversation"


class ConversationCreate(ConversationBase):
    """Schema for creating a conversation"""
    pass


class ConversationResponse(ConversationBase):
    """Schema for conversation response"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Schema for chat request"""
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[int] = None
    stream: bool = False


class ChatResponse(BaseModel):
    """Schema for chat response"""
    message: str
    conversation_id: int
    metadata: Optional[Dict[str, Any]] = None
    

class ConversationListResponse(BaseModel):
    """Schema for listing conversations"""
    conversations: List[ConversationResponse]
    total: int