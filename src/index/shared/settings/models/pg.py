from __future__ import annotations

from shared.base import BaseModel


class PostgresSettings(BaseModel):
    host: str
    username: str
    password: str
    db: str
