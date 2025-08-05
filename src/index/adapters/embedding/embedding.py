from __future__ import annotations

from functools import cached_property

from langchain_ollama import OllamaEmbeddings
from shared.base.base_model import BaseModel
from shared.logging.logger import get_logger
from shared.settings.settings import OllamaSettings

logger = get_logger(__name__)


class EmbeddingModel(BaseModel):
    ollama_settings: OllamaSettings

    @cached_property
    def client(self) -> OllamaEmbeddings:
        logger.info('Setting Ollama embeddings successfully!')
        return OllamaEmbeddings(
            model=self.ollama_settings.embedding_model,
            base_url=self.ollama_settings.base_url,
        )
    