from __future__ import annotations

import unittest

from adapters.qdrant.qdrant import QdrantModel
from shared.settings import Settings


class TestQdrantModel(unittest.TestCase):
    def setUp(self):
        try:
            self.settings = Settings()
        except Exception as e:
            self.fail(f'Failed to load settings from .env: {e}')

        try:
            self.model = QdrantModel(settings=self.settings)
        except Exception as e:
            self.fail(f'Failed to initialize QdrantModel: {e}')

    def test_client_initialization_and_collection_creation(self):
        """Test whether client initializes and creates the collection (if not exists)"""
        client = self.model.client
        collections = client.get_collections().collections
        collection_names = [c.name for c in collections]
        self.assertIn(self.settings.qdrant.collection_name, collection_names)

    def test_initial_vectorstore_creation(self):
        """Test whether vectorstore initializes without error"""
        try:
            _ = self.model.initial_vectorstore
        except Exception as e:
            self.fail(f'Initial vectorstore failed: {e}')

    def test_seed_with_valid_data(self):
        """Test seeding Qdrant with valid mock document"""
        doc = type('MockDoc', (), {})()
        doc.text = 'sample text'
        doc.meta = type('Meta', (), {})()
        doc.meta.origin = type('Origin', (), {})()
        doc.meta.origin.filename = r'D:\HIT-AIE-2024\RAG_HISTORY_VN\chatbot-Conquer-All\src\index\tests\test.pdf'
        doc.meta.doc_items = [
            type(
                'Item', (), {
                    'prov': [
                        type(
                            'Page', (), {'page_no': 1},
                        ), type('Page', (), {'page_no': 2}),
                    ],
                },
            )(),
        ]
        doc.meta.headings = ['Introduction']

        try:
            self.model.seed([doc])
        except Exception as e:
            self.fail(f'Seeding with valid data failed: {e}')

    def test_seed_with_invalid_doc(self):
        """Test seeding Qdrant with invalid document (should skip)"""
        doc = type('MockDoc', (), {})()
        doc.text = None
        self.model.seed([doc])


if __name__ == '__main__':
    unittest.main()
