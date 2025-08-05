from __future__ import annotations

import uuid
from typing import Optional

from pydantic import BaseModel


class ErrorSSEData(BaseModel):
    error: str
    details: str | None


class StreamAgentInput(BaseModel):
    user_id: uuid.UUID
    conversation_id: Optional[uuid.UUID] = None
    query: str


class StreamAgentOutput(BaseModel):
    content: Optional[str] = ''
    args: Optional[dict] = {}
    name: str
    id: uuid.UUID
    finishReason: Optional[str]
    conversation_id: Optional[uuid.UUID] = None
