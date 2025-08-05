from __future__ import annotations

import uuid
from abc import ABC
from abc import abstractmethod
from collections.abc import Sequence

from sqlalchemy.orm import Session

from ..schemas import Message


class MessageRepository(ABC):
    @abstractmethod
    def insert_message(self, session: Session, model: Message) -> Message | None:
        raise NotImplementedError()

    @abstractmethod
    def update_message(self, session: Session, model: Message) -> Message | None:
        raise NotImplementedError()

    @abstractmethod
    def delete_message(self, session: Session, id: uuid.UUID) -> Message | None:
        raise NotImplementedError()

    @abstractmethod
    def get_message_by_id(self, session: Session, id: uuid.UUID) -> Message | None:
        raise NotImplementedError()

    @abstractmethod
    def get_message(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[Message] | None:
        raise NotImplementedError()
