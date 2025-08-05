from __future__ import annotations

import uuid
from collections.abc import Sequence
from functools import partial
from typing import cast

from sqlalchemy.orm import Session
from structlog.stdlib import get_logger

from ...models import Document as DocumentModel
from ..repository.document import DocumentRepository
from ..schemas import Document
from ..utils import _delete
from ..utils import _get_data
from ..utils import _get_data_by_id
from ..utils import _insert
from ..utils import _update

logger = get_logger(__name__)

_insert_method = partial(_insert, logger, DocumentModel, Document)
_update_method = partial(_update, logger, DocumentModel, Document)
_delete_method = partial(_delete, logger, DocumentModel, Document)
_get_method = partial(_get_data, logger, DocumentModel, Document)
_get_by_id_method = partial(_get_data_by_id, logger, DocumentModel, Document)


class DocumentController(DocumentRepository):
    def insert_document(self, session: Session, model: Document) -> Document:
        """
        Insert a new Document record into the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Document): Document data to insert.

        Returns:
            Document: The inserted Document object.
        """
        return cast(Document, _insert_method(session, model))

    def update_document(self, session: Session, model: Document) -> Document | None:
        """
        Update an existing Document record in the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Document): Document data to update.

        Returns:
            Document | None: The updated Document object, or None if not found.
        """
        result = _update_method(session, model)
        return cast(Document, result) if result else None

    def delete_document(self, session: Session, id: uuid.UUID) -> Document | None:
        """
        Delete a Document record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Document to delete.

        Returns:
            Document | None: The deleted Document object, or None if not found.
        """
        result = _delete_method(session, id)
        return cast(Document, result) if result else None

    def get_document_by_id(self, session: Session, id: uuid.UUID) -> Document | None:
        """
        Retrieve a Document record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Document to retrieve.

        Returns:
            Document | None: The Document object, or None if not found.
        """
        result = _get_by_id_method(session, id)
        return cast(Document, result) if result else None

    def get_document(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[Document] | None:
        """
        Retrieve a list of Document records from the database with optional filtering, ordering, and limiting.

        Args:
            session (Session): SQLAlchemy session object.
            filter (dict[str, object] | None): Filter conditions for the query.
            order_by (Sequence | None): Ordering for the query.
            limit (int | None): Maximum number of records to return.

        Returns:
            list[Document] | None: List of Document objects, or None if no records found.
        """
        result = _get_method(session, filter, order_by, limit)
        return cast(list[Document], result) if result else None
