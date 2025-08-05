from __future__ import annotations

import unittest
from pathlib import Path

from services.ingestion_service import DocumentIngestionInput
from services.ingestion_service import DocumentIngestionService
from adapters.qdrant.qdrant import QdrantModel
from shared.settings import Settings


class TestDocumentIngestion(unittest.IsolatedAsyncioTestCase):
    """
    Integration test for the DocumentIngestionService using a real document.
    """

    file_path: str
    service: DocumentIngestionService
    collection_name: str

    def setUp(self) -> None:
        self.file_path = str(Path('src/index/tests/test1.pdf'))

        # Load settings from .env
        settings = Settings()

        self.service = DocumentIngestionService(
            converter=settings.converter,
            chunker_settings=settings.chunker,
            qdrant=settings.qdrant,
        )
        self.collection_name = settings.qdrant.collection_name

    async def test_ingest_real_document(self) -> None:
        self.assertTrue(
            Path(self.file_path).exists(),
            f'Test file does not exist: {self.file_path}',
        )

        try:
            result = await self.service.process(
                inputs=DocumentIngestionInput(file_path=self.file_path),
            )
            self.assertTrue(result.status, 'Ingestion returned False status')
        except Exception as e:
            self.fail(f'Ingestion raised an unexpected exception: {e}')

        # Khởi tạo QdrantModel lại từ thông tin trong service
        qdrant = QdrantModel(
            openai_settings=self.service.qdrant_model.openai_settings,
            qdrant_settings=self.service.qdrant_model.qdrant_settings,
        )
        search_result = qdrant.client.count(
            collection_name=self.collection_name,
        )
        self.assertGreater(
            search_result.count, 0,
            'No vectors were stored in Qdrant.',
        )

    def test_initialization(self) -> None:
        self.assertIsNotNone(
            self.service.loader,
            'Document loader not initialized',
        )
        self.assertIsNotNone(self.service.chunker, 'Chunker not initialized')
        self.assertIsNotNone(
            self.service.qdrant_model,
            'Qdrant not initialized',
        )
        self.assertIsNotNone(
            self.service.chunker.tokenizer, 'Tokenizer missing',
        )


if __name__ == '__main__':
    unittest.main()
