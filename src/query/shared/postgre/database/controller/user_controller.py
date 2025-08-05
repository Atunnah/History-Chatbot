from __future__ import annotations

import uuid
from collections.abc import Sequence
from functools import partial
from typing import cast

from sqlalchemy.orm import Session
from structlog.stdlib import get_logger

from ...models import User as UserModel
from ..repository import Repository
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


class UserController(Repository):
    def insert(self, session: Session, model: User) -> User:
        return cast(User, _insert_method(session, model))

    def update(self, session: Session, model: User) -> User | None:
        result = _update_method(session, model)
        return cast(User, result) if result else None

    def delete(self, session: Session, id: uuid.UUID) -> User | None:
        result = _delete_method(session, id)
        return cast(User, result) if result else None

    def get_by_id(self, session: Session, id: uuid.UUID) -> User | None:
        result = _get_by_id_method(session, id)
        return cast(User, result) if result else None

    def get_all(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[User] | None:
        result = _get_method(session, filter, order_by, limit)
        return cast(list[User], result) if result else None
