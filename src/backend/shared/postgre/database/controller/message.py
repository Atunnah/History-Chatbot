from __future__ import annotations

import uuid
from collections.abc import Sequence
from functools import partial
from typing import cast

from sqlalchemy.orm import Session
from structlog.stdlib import get_logger

from ...models import Message as MessageModel
from ..repository.message import MessageRepository
from ..schemas import Message
from ..utils import _delete
from ..utils import _get_data
from ..utils import _get_data_by_id
from ..utils import _insert
from ..utils import _update

logger = get_logger(__name__)

_insert_method = partial(_insert, logger, MessageModel, Message)
_update_method = partial(_update, logger, MessageModel, Message)
_delete_method = partial(_delete, logger, MessageModel, Message)
_get_method = partial(_get_data, logger, MessageModel, Message)
_get_by_id_method = partial(_get_data_by_id, logger, MessageModel, Message)


class MessageController(MessageRepository):
    def insert_message(self, session: Session, model: Message) -> Message:
        """
        Insert a new Message record into the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Message): Message data to insert.

        Returns:
            Message: The inserted Message object.
        """
        return cast(Message, _insert_method(session, model))

    def update_message(self, session: Session, model: Message) -> Message | None:
        """
        Update an existing Message record in the database.

        Args:
            session (Session): SQLAlchemy session object.
            model (Message): Message data to update.

        Returns:
            Message | None: The updated Message object, or None if not found.
        """
        result = _update_method(session, model)
        return cast(Message, result) if result else None

    def delete_message(self, session: Session, id: uuid.UUID) -> Message | None:
        """
        Delete a Message record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Message to delete.

        Returns:
            Message | None: The deleted Message object, or None if not found.
        """
        result = _delete_method(session, id)
        return cast(Message, result) if result else None

    def get_message_by_id(self, session: Session, id: uuid.UUID) -> Message | None:
        """
        Retrieve a Message record from the database by its ID.

        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the Message to retrieve.

        Returns:
            Message | None: The Message object, or None if not found.
        """
        result = _get_by_id_method(session, id)
        return cast(Message, result) if result else None

    def get_message(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[Message] | None:
        """
        Retrieve a list of Message records from the database with optional filtering, ordering, and limiting.

        Args:
            session (Session): SQLAlchemy session object.
            filter (dict[str, object] | None): Filter conditions for the query.
            order_by (Sequence | None): Ordering for the query.
            limit (int | None): Maximum number of records to return.

        Returns:
            list[Message] | None: List of Message objects, or None if no records found.
        """
        result = _get_method(session, filter, order_by, limit)
        return cast(list[Message], result) if result else None
