from __future__ import annotations

import uuid
from collections.abc import Sequence
from functools import partial
from typing import cast

from sqlalchemy.orm import Session
from structlog.stdlib import get_logger

from ...models import User as UserModel
from ..repository.user import UserRepository
from ..schemas import User
from ..utils import _delete
from ..utils import _get_data
from ..utils import _get_data_by_id
from ..utils import _insert
from ..utils import _update

logger = get_logger(__name__)

_insert_method = partial(_insert, logger, UserModel, User)
_update_method = partial(_update, logger, UserModel, User)
_delete_method = partial(_delete, logger, UserModel, User)
_get_method = partial(_get_data, logger, UserModel, User)
_get_by_id_method = partial(_get_data_by_id, logger, UserModel, User)


class UserController(UserRepository):
    def insert_user(self, session: Session, model: User) -> User:
        """
        Insert a new User record into the database.
        Args:
            session (Session): SQLAlchemy session object.
            model (User): User data to insert.
        Returns:
            User: The inserted User object.
        """
        return cast(User, _insert_method(session, model))

    def update_user(self, session: Session, model: User) -> User | None:
        """
        Update an existing User record in the database.
        Args:
            session (Session): SQLAlchemy session object.
            model (User): User data to update.
        Returns:
            User | None: The updated User object, or None if not found.
        """
        result = _update_method(session, model)
        return cast(User, result) if result else None

    def delete_user(self, session: Session, id: uuid.UUID) -> User | None:
        """
        Delete a User record from the database by its ID.
        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the User to delete.
        Returns:
            User | None: The deleted User object, or None if not found.
        """
        result = _delete_method(session, id)
        return cast(User, result) if result else None

    def get_user_by_id(self, session: Session, id: uuid.UUID) -> User | None:
        """
        Retrieve a User record from the database by its ID.
        Args:
            session (Session): SQLAlchemy session object.
            id (uuid.UUID): ID of the User to retrieve.
        Returns:
            User | None: The User object, or None if not found.
        """
        result = _get_by_id_method(session, id)
        return cast(User, result) if result else None

    def get_user(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[User] | None:
        """
        Retrieve a list of User records from the database with optional filtering, ordering, and limiting.
        Args:
            session (Session): SQLAlchemy session object.
            filter (dict[str, object] | None): Filter conditions for the query.
            order_by (Sequence | None): Ordering for the query.
            limit (int | None): Maximum number of records to return.
        Returns:
            list[User] | None: List of User objects, or None if no records found.
        """
        result = _get_method(session, filter, order_by, limit)
        return cast(list[User], result) if result else None
    