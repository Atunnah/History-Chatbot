from __future__ import annotations

from functools import cached_property
from uuid import uuid4

from langchain.schema import Document
from langchain_community.vectorstores import Qdrant
from qdrant_client import models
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
        return EmbeddingModel(ollama_settings=self.settings.ollama)

    @cached_property
    def client(self) -> QdrantClient:
        try:
            client = QdrantClient(
                url=self.settings.qdrant.host,
                api_key=self.settings.qdrant.api_key,
            )

            collections = client.get_collections().collections
            existing_collections = [c.name for c in collections]

            collection_name = self.settings.qdrant.collection_name
            vector_config = models.VectorParams(
                size=768,
                distance=models.Distance.COSINE,
            )

            if collection_name not in existing_collections:
                client.create_collection(
                    collection_name=collection_name,
                    vectors_config=vector_config,
                )
                logger.info(
                    'Created new Qdrant collection',
                    extra={'collection': collection_name},
                )
            else:
                logger.info(
                    'Qdrant collection already exists',
                    extra={'collection': collection_name},
                )

            return client

        except Exception as e:
            logger.error(
                'Failed to initialize Qdrant client',
                extra={'error': str(e)},
            )
            raise

    @cached_property
    def initial_vectorstore(self) -> Qdrant:
        try:
            logger.info(
                'Initializing vectorstore',
                extra={'collection': self.settings.qdrant.collection_name},
            )
            vectorstore = Qdrant(
                client=self.client,
                collection_name=self.settings.qdrant.collection_name,
                embeddings=self.embedding.client,
            )
            logger.info(
                'Initialized vectorstore successfully',
                extra={'collection': self.settings.qdrant.collection_name},
            )
            return vectorstore
        except Exception as e:
            logger.error(
                'Failed to initialize vectorstore',
                extra={'error': str(e)},
            )
            raise

    def seed(self, data: list) -> None:
        try:
            logger.info(
                'Seeding vectorstore with documents',
                extra={'input_size': len(data)},
            )

            documents = []
            for doc in data:
                try:
                    doc_name = getattr(
                        getattr(doc.meta, 'origin', None), 'filename', '',
                    ) or ''

                    pages = []
                    if hasattr(doc.meta, 'doc_items'):
                        for item in doc.meta.doc_items:
                            if hasattr(item, 'prov'):
                                pages.extend([p.page_no for p in item.prov])
                    pages = sorted(set(pages))

                    heading = doc.meta.headings[0] if getattr(
                        doc.meta, 'headings', [],
                    ) else ''

                    metadata = {
                        'document_id': str(uuid4()),
                        'document_name': doc_name,
                        'page_number': pages,
                        'section_heading': heading,
                    }

                    documents.append(
                        Document(
                            page_content=doc.text or '',
                            metadata=metadata,
                        ),
                    )

                except Exception as e:
                    logger.warning(
                        'Failed to process individual document',
                        extra={'error': str(e)},
                    )
                    continue

            if not documents:
                logger.warning(
                    'No valid documents to insert',
                    extra={'input_size': len(data)},
                )
                return

            uuids = [str(uuid4()) for _ in range(len(documents))]

            logger.info(
                'Adding documents to vectorstore',
                extra={
                    'num_documents': len(documents),
                    'collection': self.settings.qdrant.collection_name,
                },
            )
            vectorstore = self.initial_vectorstore
            vectorstore.add_documents(documents=documents, ids=uuids)

            logger.info(
                'Added documents to Qdrant successfully',
                extra={
                    'inserted': len(documents),
                    'collection': self.settings.qdrant.collection_name,
                },
            )

        except Exception as e:
            logger.error(
                'Failed to seed vectorstore',
                extra={'error': str(e)},
            )
            raise
