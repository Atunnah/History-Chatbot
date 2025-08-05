from __future__ import annotations

from shared.base import BaseModel


class ChunkerSettings(BaseModel):
    max_tokens: int
    tokenizer: str
