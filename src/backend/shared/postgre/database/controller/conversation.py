from __future__ import annotations

import uuid
from collections.abc import Sequence
from functools import partial
from typing import cast

from sqlalchemy.orm import Session
from structlog.stdlib import get_logger

from ...models import Conversation as ConversationModel
from ..repository.conversation import ConversationRepository
from ..schemas import Conversation
from ..utils import _delete
from ..utils import _get_data
from ..utils import _get_data_by_id
from ..utils import _insert
from ..utils import _update

logger = get_logger(__name__)

_insert_method = partial(_insert, logger, ConversationModel, Conversation)
_update_method = partial(_update, logger, ConversationModel, Conversation)
_delete_method = partial(_delete, logger, ConversationModel, Conversation)
_get_method = partial(_get_data, logger, ConversationModel, Conversation)
_get_by_id_method = partial(
    _get_data_by_id, logger,
    ConversationModel, Conversation,
)


class ConversationController(ConversationRepository):
    def insert_conversation(self, session: Session, model: Conversation) -> Conversation:
        """
        Insert a new Conversation record into the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Conversation): Conversation data to insert.

        Returns:
            Conversation: The inserted Conversation object.
        """
        return cast(Conversation, _insert_method(session, model))

    def update_conversation(self, session: Session, model: Conversation) -> Conversation | None:
        """
        Update an existing Conversation record in the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Conversation): Conversation data to update.

        Returns:
            Conversation | None: The updated Conversation object, or None if not found.
        """
        result = _update_method(session, model)
        return cast(Conversation, result) if result else None

    def delete_conversation(self, session: Session, id: uuid.UUID) -> Conversation | None:
        """
        Delete a Conversation record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Conversation to delete.

        Returns:
            Conversation | None: The deleted Conversation object, or None if not found.
        """
        result = _delete_method(session, id)
        return cast(Conversation, result) if result else None

    def get_conversation_by_id(self, session: Session, id: uuid.UUID) -> Conversation | None:
        """
        Retrieve a Conversation record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Conversation to retrieve.

        Returns:
            Conversation | None: The Conversation object, or None if not found.
        """
        result = _get_by_id_method(session, id)
        return cast(Conversation, result) if result else None

    def get_conversation(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[Conversation] | None:
        """
        Retrieve a list of Conversation records from the database with optional filtering, ordering, and limiting.

        Args:
            session (Session): SQLAlchemy session object.
            filter (dict[str, object] | None): Filter conditions for the query.
            order_by (Sequence | None): Ordering for the query.
            limit (int | None): Maximum number of records to return.

        Returns:
            list[Conversation] | None: List of Conversation objects, or None if no records found.
        """
        result = _get_method(session, filter, order_by, limit)
        return cast(list[Conversation], result) if result else None
