from __future__ import annotations

from typing import AsyncGenerator
from uuid import uuid4

from services.agent import AgentInput
from services.agent import AgentService
from domain.services import SavingHistoryInput
from domain.services import SavingHistoryService
from langchain_core.messages import HumanMessage
from shared.base import BaseService
from shared.logging import get_logger
from shared.settings.settings import Settings
from sse_starlette.sse import ServerSentEvent

from ..models.agent import ErrorSSEData
from ..models.agent import StreamAgentInput
from ..models.agent import StreamAgentOutput

logger = get_logger(__name__)


class StreamAgentService(BaseService):

    settings: Settings

    @property
    def _saving_history_service(self) -> SavingHistoryService:
        """Get SavingHistoryService instance"""
        if not hasattr(self, '_saving_history_service_instance'):
            self._saving_history_service_instance = SavingHistoryService(
                settings=self.settings,
            )
        return self._saving_history_service_instance

    @property
    def _agent_service(self) -> AgentService:
        """Initialize and return the AgentService instance."""
        if not hasattr(self, '_agent_service_instance'):
            self._agent_service_instance = AgentService(
                settings=self.settings,
            )
            logger.info('AgentService initialized successfully')
        return self._agent_service_instance

    async def process(self, input: StreamAgentInput) -> AsyncGenerator[StreamAgentOutput, None]:
        """
        Streams messages from the Agent service.
        Uses the AgentService.process method to yield streaming responses.
        """
        logger.info(
            f"Starting Agent message stream for conversation_id: {input.conversation_id}, query: '{input.query}'",
        )

        # Check if agent_service is available
        if self._agent_service is None:
            error_data = ErrorSSEData(
                error='ServiceUnavailableError',
                details='AgentService is not available. Please try again later.',
            )
            yield ServerSentEvent(event='error', data=error_data.model_dump_json())
            return

        # Additional validation
        if len(input.query.strip()) > 10000:  # Example validation
            error_data = ErrorSSEData(
                error='ValidationError',
                details='Query too long (max 10000 characters)',
            )
            yield ServerSentEvent(event='error', data=error_data.model_dump_json())
            return

        agent_input = AgentInput(
            conversation_id=input.conversation_id,
            messages=[HumanMessage(content=input.query)],
        )

        full_response = ''

        try:
            async for msg in self._agent_service.process(agent_input):
                logger.info('Received message: %s', msg)

                if hasattr(msg, 'content') and (
                    msg.content or
                    (
                        hasattr(msg, 'response_metadata') and
                        msg.response_metadata.get(
                            'finish_reason', '',
                        ) == 'stop'
                    )
                ):

                    print(f'MSG: {msg}', end='|')
                    logger.info('Received chunk: %s', msg.content)

                    payload = StreamAgentOutput(
                        content=msg.content or '',
                        name='agent',
                        id=uuid4(),
                        finishReason=getattr(msg, 'response_metadata', {}).get(
                            'finish_reason', None,
                        ),
                    )

                    if msg.content:
                        full_response += msg.content

                    yield payload.model_dump_json()

            logger.info(
                'AI processing complete for user %s',
                input.conversation_id,
            )
            logger.info(f'Full response: {full_response}')

            # Save the full response to the database
            if input.conversation_id and full_response.strip():
                await self._saving_history_service.save_assistant_message(input.conversation_id, full_response)
            # Save user message to the database
            saving_history_input = SavingHistoryInput(
                user_id=input.user_id,
                conversation_id=input.conversation_id,
                user_message=input.query,
                assistant_message=full_response,
            )
            await self._saving_history_service.process(saving_history_input)

        except ValueError as e:
            logger.error(
                f'Validation error in Agent stream for user {input.conversation_id}: {e}', exc_info=True,
            )
            error_data = ErrorSSEData(
                error='ValidationError',
                details=f'Invalid input: {str(e)}',
            )
            yield ServerSentEvent(event='error', data=error_data.model_dump_json())
        except TimeoutError as e:
            logger.error(
                f'Timeout error in Agent stream for user {input.conversation_id}: {e}', exc_info=True,
            )
            error_data = ErrorSSEData(
                error='TimeoutError',
                details='Request timed out. Please try again.',
            )
            yield ServerSentEvent(event='error', data=error_data.model_dump_json())
        except Exception as e:
            logger.error(
                f'Unexpected error processing Agent stream for user {input.conversation_id}: {e}', exc_info=True,
            )
            error_data = ErrorSSEData(
                error=type(e).__name__,
                details=f'Internal server error: {str(e)}',
            )
            yield ServerSentEvent(event='error', data=error_data.model_dump_json())
        finally:
            logger.info(
                f'Agent message stream ended for conversation_id: {input.conversation_id}',
            )
