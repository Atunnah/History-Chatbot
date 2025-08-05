from __future__ import annotations

from functools import cached_property
from typing import List

from adapters import OpenAIAPIInput
from adapters import OpenAIAPIService
from adapters import QdrantModel as QdrantService
from langchain.schema import Document
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import Qdrant
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.settings import Settings

from .prompt import SYSTEM_PROMPT

logger = get_logger(__name__)


class RetrieverInput(BaseModel):
    """
    Input model for the RetrieverService, containing the user's query.
    """
    query: str


class RetrieverOutput(BaseModel):
    """
    Output model for the RetrieverService, containing a list of retrieved documents.
    """
    documents: List[Document]


class RetrieverService(BaseService):
    """
    Service responsible for retrieving relevant documents based on a user's query.
    It leverages BM25 retrieval and a reciprocal rank fusion (RRF) algorithm to enhance search results.
    """
    settings: Settings

    @property
    def openai_api(self) -> OpenAIAPIService:
        """Initializes and returns an OpenAI API service instance."""
        # return OpenAIAPIService(settings=self.settings.openai)
        return OpenAIAPIService(settings=self.settings.groq)

    @property
    def qdrant_service(self) -> QdrantService:
        """Initializes and returns a Qdrant service instance."""
        return QdrantService(settings=self.settings)

    @cached_property
    def get_retriever(self) -> BM25Retriever:
        """
        Initializes and returns a BM25 retriever.

        The retriever is initialized using documents retrieved from a Qdrant vector store.
        If retrieving from Qdrant fails, a retriever with a default error message is returned.

        Returns:
            BM25Retriever: A BM25 retriever instance configured with documents from the Qdrant store,
                           or a retriever containing a default error message document if initialization fails.
        """
        # Initial vector store
        vector_store: Qdrant = self.qdrant_service.vectorstore
        collection_name = self.qdrant_service.settings.qdrant.collection_name

        try:
            documents = [
                Document(page_content=doc.page_content, metadata=doc.metadata)
                for doc in vector_store.similarity_search('', k=100)
            ]
            if not documents:
                raise ValueError(
                    f"Don't find documents in collection '{collection_name}' ",
                )

            bm25_retriever = BM25Retriever.from_documents(documents=documents)
            bm25_retriever.k = 4

            logger.info('Retriever successfully!')
            return bm25_retriever

        except Exception as e:
            logger.error(f'Error during retriever initialization: {str(e)}')
            default_doc = [
                Document(
                    page_content='An error occurred while connecting to the database. Please try again later.',
                    metadata={'source': 'error'},
                ),
            ]
            logger.info('Retriever Fail!')
            return BM25Retriever.from_documents(default_doc)

    def rrf_algorithm(self, docs_lists: List[List[Document]], rrf_k: int = 60) -> List[Document]:
        """
        Implements the Reciprocal Rank Fusion (RRF) algorithm to combine results from multiple retrievers.

        Args:
            docs_lists (List[List[Document]]): A list of document lists, where each inner list represents the
                                                 results from a single retriever.
            rrf_k (int): The RRF parameter 'k', which influences the weighting of documents based on their rank.
                           A higher value gives more weight to higher-ranked documents.  Defaults to 60.

        Returns:
            List[Document]: A single list of documents, ranked according to the RRF algorithm.
        """
        score_dict: dict[str, float] = {}
        doc_mapping: dict[str, Document] = {}
        for doc_list in docs_lists:
            for rank, doc in enumerate(doc_list, start=1):
                key = self.get_doc_key(doc)
                score = 1 / (rrf_k + rank)
                if key in score_dict:
                    score_dict[key] += score
                else:
                    score_dict[key] = score
                    doc_mapping[key] = doc
        sorted_keys = sorted(
            score_dict.items(),
            key=lambda x: x[1], reverse=True,
        )
        return [doc_mapping[key] for key, _ in sorted_keys]

    def get_doc_key(self, doc: Document) -> str:
        """
        Generates a unique key for a Document object based on its content and metadata.

        Args:
            doc (Document): The Document object to generate a key for.

        Returns:
            str: A string key containing the document's page content and metadata items.
        """
        meta_items = tuple(
            sorted(
                (str(k), str(v))
                for k, v in doc.metadata.items()
            ),
        ) if doc.metadata else ()
        # Convert tuple to string for use as dictionary key
        return str((doc.page_content, meta_items))

    def process(self, input: RetrieverInput) -> RetrieverOutput:
        """
        Processes the retrieval step for a given graph state.

        This method generates multiple queries from the original question, retrieves documents using a BM25 retriever
        for each query, and combines the results using the RRF algorithm. The top 4 documents are then returned.

        Args:
            state (GraphState): The current state of the graph, containing the user's question.

        Returns:
            GraphState: A new graph state containing the top 4 retrieved documents.
        """
        logger.info('---ROUTE RETRIEVER---')

        # Create OpenAI API input with proper structure
        openai_input = OpenAIAPIInput()

        openai_result = self.openai_api.process(openai_input)
        chain = openai_result.chain

        generated_queries = chain.invoke({
            'query': input.query,
            'system_prompt': SYSTEM_PROMPT,
        })

        print(generated_queries)
        queries = [
            line.strip()
            for line in generated_queries.content.splitlines() if line.strip()
        ]

        docs_lists = []
        for q in queries:
            docs = self.get_retriever.invoke(q)
            docs_lists.append(docs)

        combined_docs = self.rrf_algorithm(docs_lists)

        logger.info('Retrieval and fusion successfully!')
        return RetrieverOutput(documents=combined_docs[:4])
