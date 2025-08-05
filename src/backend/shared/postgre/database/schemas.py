from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field


class Identified(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)


class Dated(BaseModel):
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DatabaseSchema(Identified, Dated):
    model_config = ConfigDict(
        from_attributes=True,
        arbitrary_types_allowed=True,
    )


class User(DatabaseSchema):
    name: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None


class Conversation(DatabaseSchema):
    user_id: uuid.UUID
    name_conver: Optional[str] = None
    status: Optional[str] = None
    language: Optional[str] = None


class Message(DatabaseSchema):
    conversation_id: uuid.UUID
    type: Optional[str] = None
    content: Optional[str] = None


class Document(DatabaseSchema):
    document_name: Optional[str] = None
    version: Optional[int] = None
    link: Optional[str] = None
    user_id: Optional[uuid.UUID] = None
