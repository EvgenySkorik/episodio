from datetime import datetime

from pydantic import BaseModel, Field


class ChatMessageIn(BaseModel):
    user_id: int = 0
    user_name: str = "Аноним"
    message: str = Field(..., min_length=1, max_length=2000)


class ChatMessageOut(BaseModel):
    type: str = "message"
    user_id: int
    user_name: str
    message: str
    timestamp: str