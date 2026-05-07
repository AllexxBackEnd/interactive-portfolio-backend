import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class LeadCreate(BaseModel):
    source: Literal["quiz", "form", "calculator", "similar"]
    name: str | None = None
    contact: str | None = None
    description: str | None = None
    project_type: str | None = None
    budget: str | None = None
    deadline: str | None = None
    calculator_config: str | None = None


class LeadRead(BaseModel):
    id: uuid.UUID
    source: str
    name: str | None
    contact: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
