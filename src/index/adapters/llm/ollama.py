from __future__ import annotations

from functools import cached_property
from typing import Optional
from typing import Type

from langchain.prompts import ChatPromptTemplate
from langchain.prompts import MessagesPlaceholder
from langchain_core.runnables.base import RunnableSequence
from langchain_ollama import ChatOllama
from shared.base import BaseModel
from shared.base import BaseService
from shared.enum.enum_vars import RoleType
from shared.logging.logger import get_logger
from shared.settings.settings import OllamaSettings

logger = get_logger(__name__)


class OllamaInput(BaseModel):
    router: Optional[Type[BaseModel]] = None
    chat_history: Optional[list] = None


class OllamaOutput(BaseModel):
    chain: RunnableSequence


class OllamaService(BaseService):
    settings: OllamaSettings

    @cached_property
    def client(self) -> ChatOllama:
        logger.info('Setting ollama_llm successfully!')
        return ChatOllama(
            base_url=self.settings.base_url,
            model=self.settings.model_name,
            temperature=self.settings.temperature,
            streaming=True,
        )

    def process(self, input: OllamaInput) -> OllamaOutput:
        """
        Process the input to create a chain based on router configuration.

        Args:
            input: OllamaInput containing optional router and chat_history
        Returns:
            OllamaOutput containing the created chain
        """
        # Create messages list - include chat_history placeholder only if chat_history is provided
        messages = [
            (RoleType.SYSTEM, '{system_prompt}'),
            (RoleType.HUMAN, '{query}'),
        ]

        # Add chat history placeholder only if chat_history is available
        if input.chat_history is not None:
            messages.append(
                MessagesPlaceholder(
                    variable_name=RoleType.CHAT_HISTORY,
                ),
            )

        # Check if router is provided and has structured output capability
        if input.router is not None:
            # Create prompt template with conditional chat history
            prompt = ChatPromptTemplate.from_messages(messages)
            # Create chain with structured output similar to the router example
            chain = prompt | self.client.with_structured_output(input.router)
            logger.info('Created chain with structured output successfully!')
        else:
            # Create simple chain without structured output
            prompt = ChatPromptTemplate.from_messages(messages)
            chain = prompt | self.client
            logger.info('Created simple chain successfully!')

        return OllamaOutput(chain=chain)
    