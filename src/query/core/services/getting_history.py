from __future__ import annotations

import uuid
from typing import List
from typing import Optional

from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.postgre import SQLDatabase
from shared.postgre.database import MessageController
from shared.settings.settings import PostgresSettings

logger = get_logger(__name__)


class GettingHistoryInput(BaseModel):
    """Input model for GettingHistoryService"""
    conversation_id: Optional[uuid.UUID]


class GettingHistoryOutput(BaseModel):
    """Output model for GettingHistoryService"""
    history: List[str]


class GettingHistoryService(BaseService):
    """Service to handle conversation history operations"""

    settings: PostgresSettings

    @property
    def postgres_db(self) -> SQLDatabase:
        """Get postgres_db instance"""
        return SQLDatabase(
            host=self.settings.host,
            port=self.settings.port,
            db=self.settings.db,
            username=self.settings.username,
            password=self.settings.password,
        )

    @property
    def message_controller(self) -> MessageController:
        """Get message controller instance"""
        return MessageController()

    def process(self, input: GettingHistoryInput) -> GettingHistoryOutput:
        """
        Get conversation history by conversation_id

        Args:
            input: GettingHistoryInput with conversation_id

        Returns:
            List of message contents as strings
        """
        try:
            # Handle None conversation_id
            if not input.conversation_id:
                logger.info(
                    f'No history found for conversation_id: {input.conversation_id}',
                )
                return GettingHistoryOutput(history=[])

            with self.postgres_db.sessionmaker() as session:
                # Get messages filtered by conversation_id, ordered by created_at
                messages = self.message_controller.get_all(
                    session=session,
                    filter={'conversation_id': input.conversation_id},
                    order_by=['created_at'],  # Order by creation time
                    limit=self.settings.limit,
                )

                if not messages:
                    logger.info(
                        f'No history found for conversation_id: {input.conversation_id}',
                    )
                    return GettingHistoryOutput(history=[])

                # Extract content from messages
                history = []
                for message in messages:
                    if message.content:
                        # Format as "type: content" if type exists, otherwise just content
                        if message.type:
                            history.append(
                                f'{message.type}: {message.content}',
                            )
                        else:
                            history.append(message.content)

                logger.info(
                    f'Retrieved {len(history)} messages for conversation_id: {input.conversation_id}',
                )
                return GettingHistoryOutput(history=history)

        except Exception as e:
            logger.error(
                f'Error getting history for conversation_id {input.conversation_id}: {str(e)}',
            )
            return GettingHistoryOutput(history=[])
