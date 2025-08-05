from __future__ import annotations

import uuid
from typing import Optional

from adapters import OpenAIAPIInput
from adapters import OpenAIAPIService
from pydantic import Field
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.postgre import SQLDatabase
from shared.postgre.database import Conversation
from shared.postgre.database import ConversationController
from shared.postgre.database import Message
from shared.postgre.database import MessageController
from shared.settings.settings import Settings

from .prompt import SYSTEM_PROMPT

logger = get_logger(__name__)


class Router(BaseModel):
    conver_name: str = Field(
        description='The name of the conversation',
    )
    language: str = Field(
        description='The language of the conversation',
    )


class SavingHistoryInput(BaseModel):
    """
    Input model for saving history service.
    Contains conversation_id, user_message, assistant_message, and optional user_id.
    """
    conversation_id: Optional[uuid.UUID] = None
    user_message: str
    assistant_message: str
    user_id: uuid.UUID


class SavingHistoryOutput(BaseModel):
    """
    Output model for saving history service.
    Contains a boolean indicating success or failure of the save operation.
    """
    status: bool


class SavingHistoryService(BaseService):

    settings: Settings

    @property
    def _postgres_db(self) -> SQLDatabase:
        """Get PostgreSQL database instance"""
        if not hasattr(self, '_postgres_db_instance'):
            self._postgres_db_instance = SQLDatabase(
                host=self.settings.postgres.host,
                port=self.settings.postgres.port,
                db=self.settings.postgres.db,
                username=self.settings.postgres.username,
                password=self.settings.postgres.password,
            )
        return self._postgres_db_instance

    @property
    def _openai_api(self) -> OpenAIAPIService:
        """Get OpenAI API service instance"""
        if not hasattr(self, '_openai_api_instance'):
            self._openai_api_instance = OpenAIAPIService(
                settings=self.settings.groq,
            )
        return self._openai_api_instance

    @property
    def _message_controller(self) -> MessageController:
        """Get message controller instance"""
        if not hasattr(self, '_message_controller_instance'):
            self._message_controller_instance = MessageController()
        return self._message_controller_instance

    @property
    def _conversation_controller(self) -> ConversationController:
        """Get conversation controller instance"""
        if not hasattr(self, '_conversation_controller_instance'):
            self._conversation_controller_instance = ConversationController()
        return self._conversation_controller_instance

    async def _save_message(self, conversation_id: uuid.UUID, content: str, message_type: str) -> bool:
        """
        Save message to the database

        Args:
            conversation_id: ID of the conversation
            content: Content of the message
            message_type: Type of message ('user' or 'assistant')

        Returns:
            bool: True if saved successfully, False if there was an error
        """
        try:
            with self._postgres_db.sessionmaker() as session:
                message = Message(
                    conversation_id=conversation_id,
                    type=message_type,
                    content=content,
                )

                saved_message = self._message_controller.insert(
                    session, message,
                )
                logger.info(
                    f'Saved {message_type} message: {saved_message.id} for conversation: {conversation_id}',
                )
                return True

        except Exception as e:
            logger.error(f'Error saving {message_type} message: {e}')
            return False

    async def save_user_message(self, conversation_id: uuid.UUID, content: str) -> bool:
        """Save user message to the database"""
        return await self._save_message(conversation_id, content, 'user')

    async def save_assistant_message(self, conversation_id: uuid.UUID, content: str) -> bool:
        """Save assistant message to the database"""
        return await self._save_message(conversation_id, content, 'assistant')

    async def ensure_conversation_exists(self, name_conver: str, language: str, conversation_id: Optional[uuid.UUID] = None, user_id: Optional[uuid.UUID] = None) -> Optional[uuid.UUID]:
        """
        Ensure the conversation exists in the database, create a new one if not

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user (can be None if not available)

        Returns:
            UUID: The conversation ID if it exists or was created successfully, None if failed
        """
        try:
            with self._postgres_db.sessionmaker() as session:
                # Generate a new ID if not provided
                conversation_id = conversation_id or uuid.uuid4()

                # Check if the conversation already exists
                existing_conv = self._conversation_controller.get_by_id(
                    session, conversation_id,
                )

                if existing_conv:
                    logger.info(
                        f'Conversation {conversation_id} already exists',
                    )
                    return conversation_id

                # Create a new conversation if it doesn't exist
                conversation = Conversation(
                    id=conversation_id,
                    user_id=user_id,
                    name_conver=name_conver,
                    status='active',
                    language=language,
                )

                saved_conv = self._conversation_controller.insert(
                    session, conversation,
                )
                logger.info(f'Created new conversation: {saved_conv.id}')
                return saved_conv.id

        except Exception as e:
            logger.error(f'Error ensuring conversation exists: {e}')
            return None

    async def process(self, input: SavingHistoryInput) -> SavingHistoryOutput:
        """
        Save the entire conversation (user message + assistant response) to the database

        Args:
            conversation_id: ID of the conversation
            user_message: User's message
            assistant_message: Assistant's response
            user_id: ID of the user (optional)

        Returns:
            bool: True if saved successfully, False if there was an error
        """
        try:
            # Get the chain from OpenAI service
            openai_input = OpenAIAPIInput(
                router=Router,
            )
            openai_result = self._openai_api.process(openai_input)
            chain = openai_result.chain
            result = await chain.ainvoke({
                'system_prompt': SYSTEM_PROMPT,
                'query': input.user_message,
            })
            name_conver = result.conver_name
            language = result.language

            # Ensure the conversation exists
            conversation_id = await self.ensure_conversation_exists(name_conver=name_conver, language=language, conversation_id=input.conversation_id, user_id=input.user_id)

            if not conversation_id:
                logger.error(
                    f'Failed to ensure conversation exists for conversation: {input.conversation_id}',
                )
                return SavingHistoryOutput(status=False)

            # Save user message
            user_saved = await self.save_user_message(conversation_id=conversation_id, content=input.user_message)

            # Save assistant response
            assistant_saved = await self.save_assistant_message(conversation_id=conversation_id, content=input.assistant_message)

            if user_saved and assistant_saved:
                logger.info(
                    f'Successfully saved conversation history for conversation: {conversation_id}',
                )
                return SavingHistoryOutput(status=True)
            else:
                logger.error(
                    f'Failed to save complete conversation history for conversation: {conversation_id}',
                )
                return SavingHistoryOutput(status=False)

        except Exception as e:
            logger.error(f'Error saving conversation history: {e}')
            return SavingHistoryOutput(status=False)
