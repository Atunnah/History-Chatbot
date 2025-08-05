from __future__ import annotations

import unittest

from adapters.llm.openai import OpenAIAPIService
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from shared.settings import Settings


class TestOpenAPIModel(unittest.TestCase):
    """
    Unit tests for the OpenAPIModel class to ensure correct initialization
    of language model and embedding components using provided Settings.
    """

    def setUp(self) -> None:
        """
        Initializes Settings and OpenAPIModel instances before each test.
        Fails the test if instantiation fails.
        """
        try:
            self.settings = Settings()
        except Exception as e:
            self.fail(f'Failed to load Settings from .env: {e}')

        try:
            self.model: OpenAIAPIService = OpenAIAPIService(
                settings=self.settings,
            )
        except Exception as e:
            self.fail(f'Failed to initialize OpenAIAPIService: {e}')

    def test_llm_initialization(self) -> None:
        """
        Tests that the language model (LLM) is properly initialized
        and is an instance of ChatOpenAI.
        """
        llm = self.model.client
        self.assertIsInstance(llm, ChatOpenAI)

    def test_embedding_initialization(self) -> None:
        """
        Tests that the embedding model is properly initialized
        and is an instance of OpenAIEmbeddings.
        """
        embedding = self.model.embedding
        self.assertIsInstance(embedding, OpenAIEmbeddings)


if __name__ == '__main__':
    unittest.main()
