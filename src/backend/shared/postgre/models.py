from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship


class Base(DeclarativeBase):
    pass


class Dated(Base):
    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(insert_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        onupdate=func.now(), nullable=True,
    )


class Identified(Base):
    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True,
    )


class User(Identified, Dated):
    __tablename__ = 'user'
    name: Mapped[str] = mapped_column(String, nullable=True)
    username: Mapped[str] = mapped_column(String, nullable=True)
    password: Mapped[str] = mapped_column(String, nullable=True)
    role: Mapped[str] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(String, nullable=True)
    conversations = relationship('Conversation', back_populates='user')


class Conversation(Identified, Dated):
    __tablename__ = 'conversation'
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('user.id'))
    name_conver: Mapped[str] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=True)
    language: Mapped[str] = mapped_column(String, nullable=True)
    user = relationship('User', back_populates='conversations')
    messages = relationship('Message', back_populates='conversation')


class Message(Identified, Dated):
    __tablename__ = 'message'
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey('conversation.id'),
    )
    type: Mapped[str] = mapped_column(String, nullable=True)
    content: Mapped[str] = mapped_column(String, nullable=True)
    conversation = relationship('Conversation', back_populates='messages')


class Document(Identified, Dated):
    __tablename__ = 'documents'
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey('user.id'), nullable=True,
    )
    document_name: Mapped[str] = mapped_column(String, nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=True)
    link: Mapped[str] = mapped_column(String, nullable=True)
