from __future__ import annotations

from shared.base import BaseModel


class JWTSettings(BaseModel):
    secret_key: str
    expires_in: int
    algorithm: str
    