import uuid
from datetime import datetime

from pydantic import BaseModel


class ChatMessageCreate(BaseModel):
    session_id: uuid.UUID
    text: str


class ChatMessageRead(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    text: str
    from_visitor: bool
    created_at: datetime

    model_config = {"from_attributes": True}
