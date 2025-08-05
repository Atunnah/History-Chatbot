from __future__ import annotations

from shared.base import BaseModel


class OPENAIAPISettings(BaseModel):
    api_key: str
    embedding_model: str
    model_name: str
    temperature: float
