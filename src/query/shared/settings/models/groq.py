from __future__ import annotations

from shared.base import BaseModel


class GroqSettings(BaseModel):
    api_key: str
    model_name: str
    temperature: float

