from __future__ import annotations

import uuid
from abc import ABC
from abc import abstractmethod
from collections.abc import Sequence

from sqlalchemy.orm import Session

from ..schemas import Document


class DocumentRepository(ABC):
    @abstractmethod
    def insert_document(self, session: Session, model: Document) -> Document | None:
        raise NotImplementedError()

    @abstractmethod
    def update_document(self, session: Session, model: Document) -> Document | None:
        raise NotImplementedError()

    @abstractmethod
    def delete_document(self, session: Session, id: uuid.UUID) -> Document | None:
        raise NotImplementedError()

    @abstractmethod
    def get_document_by_id(self, session: Session, id: uuid.UUID) -> Document | None:
        raise NotImplementedError()

    @abstractmethod
    def get_document(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[Document] | None:
        raise NotImplementedError()
