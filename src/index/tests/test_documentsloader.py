from __future__ import annotations

import asyncio
import logging
import unittest
from pathlib import Path

from adapters.loader.documents_loader import DocumentsLoader
from shared.utils import get_settings

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
)


class TestDocumentsLoader(unittest.TestCase):
    """Test the DocumentsLoader class"""

    input_path: Path
    settings: get_settings
    loader: DocumentsLoader

    def setUp(self):
        self.input_path = Path(
            r'D:\HIT-AIE-2024\RAG_HISTORY_VN\chatbot-Conquer-All\src\index\tests\test.pdf',
        )
        self.settings = get_settings()
        self.loader = DocumentsLoader(settings=self.settings)

    def test_file_exists(self):
        """Ensure the input file exists before proceeding"""
        self.assertTrue(
            self.input_path.exists(),
            f'File not found: {self.input_path}',
        )

    def test_conversion(self):
        """Run document conversion and validate temp markdown files"""
        async def run():
            text, result, md1, md2 = await self.loader.get_converted_document(self.input_path)

            # Check that text content was returned
            self.assertIsInstance(text, str)
            self.assertGreater(len(text), 0)

            # Check output markdown files exist
            self.assertTrue(md1.exists(), f'Missing file: {md1}')
            self.assertTrue(md2.exists(), f'Missing file: {md2}')

            # Logger preview
            preview = md1.read_text(encoding='utf-8')[:300]
            logger.info('Preview of markdown:\n%s', preview)

        asyncio.run(run())


if __name__ == '__main__':
    unittest.main()
