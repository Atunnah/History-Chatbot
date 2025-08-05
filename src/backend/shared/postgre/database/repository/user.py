from __future__ import annotations

import uuid
from abc import ABC
from abc import abstractmethod
from collections.abc import Sequence

from sqlalchemy.orm import Session

from ..schemas import User


class UserRepository(ABC):
    @abstractmethod
    def insert_user(self, session: Session, model: User) -> User | None:
        raise NotImplementedError()

    @abstractmethod
    def update_user(self, session: Session, model: User) -> User | None:
        raise NotImplementedError()

    @abstractmethod
    def delete_user(self, session: Session, id: uuid.UUID) -> User | None:
        raise NotImplementedError()

    @abstractmethod
    def get_user_by_id(self, session: Session, id: uuid.UUID) -> User | None:
        raise NotImplementedError()

    @abstractmethod
    def get_user(
        self,
        session: Session,
        filter: dict[str, object] | None = None,
        order_by: Sequence | None = None,
        limit: int | None = None,
    ) -> list[User] | None:
        raise NotImplementedError()
