from __future__ import annotations

from shared.base import BaseModel


class MinIOSettings(BaseModel):
    host: str
    username: str
    password: str
    ssl: bool
    debug: bool
    bucket: str
