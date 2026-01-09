"""
Chatbot Schemas
"""
from datetime import datetime
from typing import List
from pydantic import BaseModel


# Chat Message Schemas
class ChatMessageCreate(BaseModel):
    message: str


class ChatMessageResponse(BaseModel):
    id: str
    user_id: str
    role: str  # "user" or "bot"
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


# Chat History Response
class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int
