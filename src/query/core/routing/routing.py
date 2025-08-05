from __future__ import annotations

from typing import Dict
from typing import Literal

from adapters import OpenAIAPIInput
from adapters import OpenAIAPIService
from pydantic import Field
from shared.agentic.state_model import GraphState
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.settings.settings import Settings

from ..services import GettingHistoryInput
from ..services import GettingHistoryService
from .prompt import SYSTEM_PROMPT
logger = get_logger(__name__)


class Router(BaseModel):
    """
    Pydantic model representing the output of the router.

    Attributes:
        next_step (Literal["retriever", "END"]):  The next step in the workflow, indicating which tool to use.
    """
    next_step: Literal['retriever', 'END'] = Field(
        description='Tool to solve a query of user',
    )


class RoutingService(BaseService):

    settings: Settings

    @property
    def openai_api(self) -> OpenAIAPIService:
        """Initializes and returns an OpenAI API service instance."""
        return OpenAIAPIService(settings=self.settings.groq)

    @property
    def getting_history_service(self) -> GettingHistoryService:
        """Initializes and returns a GettingHistoryService instance."""
        return GettingHistoryService(settings=self.settings.postgres)

    async def process(self, state: GraphState) -> Dict:
        """
            Process the state to determine the next step in the routing workflow.
        """
        # Get conversation_id from state
        conversation_id = state.get('conversation_id')

        # Load history from database using conversation_id
        if conversation_id:
            history_input = GettingHistoryInput(
                conversation_id=conversation_id,
            )
            history_output = self.getting_history_service.process(
                history_input,
            )
            history = history_output.history
            logger.info(
                f'Loaded {len(history)} messages from history for conversation {conversation_id}',
            )
        else:
            history = []
            logger.warning(
                'No conversation_id found in state, using empty history',
            )

        # query = state['messages']
        query = state['messages'][-1].content if state['messages'] else ''

        # Create OpenAI API input with proper structure
        openai_input = OpenAIAPIInput(
            chat_history=history,
            router=Router,
        )

        openai_result = self.openai_api.process(openai_input)
        chain = openai_result.chain

        result = await chain.ainvoke({
            'system_prompt': SYSTEM_PROMPT,
            'query': query,
            'chat_history': history,
        })

        return {
            'next_step': result.next_step,
            'history': history,
        }
