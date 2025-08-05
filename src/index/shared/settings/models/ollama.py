from __future__ import annotations  

from shared.base import BaseModel

class OllamaSettings(BaseModel):
    base_url: str
    embedding_model: str
    model_name: str
    temperature: float
    