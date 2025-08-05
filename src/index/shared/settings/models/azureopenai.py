from __future__ import annotations

from shared.base import BaseModel


class AZUREOPENAIAPISettings(BaseModel):
    azure_api_key: str
    azure_endpoint: str
    embedding_model: str
    azureai_deployment: str
    api_version_llm: str
    api_version_embedding: str
    temperature: float
