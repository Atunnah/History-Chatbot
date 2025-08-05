from __future__ import annotations

from contextlib import contextmanager
from functools import cached_property
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker

from ..models import Base


class SQLDatabase:
    @cached_property
    def sessionmaker(self) -> sessionmaker:
        engine = create_engine(
            f'postgresql+psycopg://{self.username}:{self.password}@{self.host}:{self.port}/{self.db}',
        )
        Base.metadata.create_all(engine)
        return sessionmaker(autoflush=False, bind=engine)

    def __init__(self, username: str, password: str, host: str, db: str, port) -> None:
        self.username = username
        self.password = password
        self.host = host
        self.db = db
        self.port = port

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        try:
            session: Session = self.sessionmaker()
            yield session
        finally:
            session.close()  # type: ignore
