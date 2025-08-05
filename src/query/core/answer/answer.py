from __future__ import annotations

from typing import AsyncGenerator
from typing import List
from typing import Union

from adapters import OpenAIAPIInput
from adapters import OpenAIAPIService
from langchain_core.messages import AIMessageChunk
from langchain_core.messages import BaseMessage
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.settings.settings import GroqSettings

from .prompt import SYSTEM_PROMPT
logger = get_logger(__name__)


class AnswerInput(BaseModel):
    history: List
    query: Union[str, List[BaseMessage]]


class AnswerOutput(BaseModel):
    """Output model for Answer service - contains the streaming response"""
    message: AIMessageChunk


class AnswerService(BaseService):

    settings: GroqSettings

    @property
    def openai_api(self) -> OpenAIAPIService:
        """Initializes and returns an OpenAI API service instance."""
        return OpenAIAPIService(settings=self.settings)

    async def process(self, input: AnswerInput) -> AsyncGenerator[BaseMessage, None]:
        """
        Process the input to generate streaming answer responses.

        Args:
            input: AnswerInput containing history and query

        Yields:
            BaseMessage: Streaming messages from the LLM
        """
        # Process query - convert messages to string if needed
        if isinstance(input.query, list):
            # Extract content from the last message if it's a list
            query_text = input.query[-1].content if input.query else ''
        else:
            query_text = input.query

        # Create OpenAI API input with proper structure
        openai_input = OpenAIAPIInput(
            chat_history=input.history,
        )

        # Get the chain from OpenAI service
        openai_result = self.openai_api.process(openai_input)
        chain = openai_result.chain

        # Stream the response
        async for msg in chain.astream(
            {
                'system_prompt': SYSTEM_PROMPT,
                'query': query_text,
                'chat_history': input.history or [],
            },
            config={'recursion_limit': 50},
            stream_mode='messages',
        ):
            yield msg
