from __future__ import annotations

from shared.base import BaseModel


class QdrantSettings(BaseModel):
    host: str
    api_key: str
    collection_name: str
