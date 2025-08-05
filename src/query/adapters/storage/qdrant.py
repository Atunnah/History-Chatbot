from __future__ import annotations

from functools import cached_property

from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from shared.base.base_model import BaseModel
from shared.logging.logger import get_logger
from shared.settings import Settings

from ..embedding.embedding import EmbeddingModel

logger = get_logger(__name__)


class QdrantModel(BaseModel):
    settings: Settings

    @property
    def embedding(self) -> EmbeddingModel:
        """ Returns the embedding model used for vectorization."""
        # return EmbeddingModel(openai_settings=self.settings.openai)
        return EmbeddingModel(ollama_settings=self.settings.ollama)

    @cached_property
    def client(self) -> Qdrant:
        """Initializes and returns a Qdrant client instance."""
        return QdrantClient(
            url=self.settings.qdrant.host,
            api_key=self.settings.qdrant.api_key,
        )

    @cached_property
    def vectorstore(self) -> Qdrant:
        """ Initializes and returns a Qdrant vector store instance."""
        return Qdrant(
            client=self.client,
            collection_name=self.settings.qdrant.collection_name,
            embeddings=self.embedding.client,
        )
