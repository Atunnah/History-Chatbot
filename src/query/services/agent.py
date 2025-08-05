from __future__ import annotations

import uuid
from functools import cached_property
from typing import AsyncGenerator
from typing import Dict
from typing import List
from typing import Optional

from core.answer import AnswerInput
from core.answer import AnswerService
from core.routing import RoutingService
from core.tools import RetrieverInput
from core.tools import RetrieverService
from langchain_core.messages.ai import AIMessageChunk
from langgraph.graph import END
from langgraph.graph import START
from langgraph.graph import StateGraph
from shared.agentic.state_model import GraphState
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging.logger import get_logger
from shared.settings.settings import Settings

logger = get_logger(__name__)


class AgentInput(BaseModel):
    conversation_id: Optional[uuid.UUID] = None
    messages: List


class AgentOutput(BaseModel):
    msg: AIMessageChunk


class AgentService(BaseService):
    """
    Service that orchestrates the agent workflow.
    It routes the input to either a retriever or an LLM based on the state.
    """

    settings: Settings

    @property
    def _routing_service(self):
        """Initialize the routing service"""
        return RoutingService(
            settings=self.settings,
        )

    @property
    def _retriever_service(self):
        """Initialize the retriever service"""
        return RetrieverService(
            settings=self.settings,
        )

    @property
    def _answer_service(self):
        """Initialize the answer service"""
        return AnswerService(settings=self.settings.groq)

    @property
    def _create_workflow(self):
        """Create and configure the workflow graph"""
        return StateGraph(GraphState)

    async def process(self, input: AgentInput) -> AsyncGenerator[AIMessageChunk, None]:
        """
        Processes the input through the agent workflow and yields streaming responses.

        Args:
            input (AgentInput): The input data for the agent.

        Yields:
            Message objects from the streaming response.
        """
        app = self.workflow
        logger.info(f'Processing input for streaming: {input}')

        try:
            # First run the workflow to get the initial output
            output = await app.ainvoke(input.model_dump())

            answer_input = AnswerInput(
                query=output.get('messages'),
                history=output.get('history'),
            )

            async for msg in self._answer_service.process(answer_input):
                yield msg

        except Exception as e:
            logger.error(f'Error in process: {e}', exc_info=True)
            raise

    @cached_property
    def workflow(self):
        """
        Defines the workflow for the agent service.

        Returns:
            app: The compiled workflow application.
        """
        workflow_graph = self._create_workflow
        routing = self._routing_service
        workflow_graph.add_edge(START, 'routing')
        workflow_graph.add_node('routing', routing.process)
        workflow_graph.add_node('retriever', self.retriever)
        workflow_graph.add_conditional_edges(
            'routing',
            self.decide_routing,
            {
                'retriever': 'retriever',
                END: END,
            },
        )
        workflow_graph.add_edge('retriever', END)

        app = workflow_graph.compile()
        logger.info('Agent workflow compiled successfully.')
        return app

    def draw_mermaid(self, xray: bool = False):
        """
        Draws the workflow in Mermaid format.

        Args:
            xray (bool): If True, includes X-ray tracing information.

        Returns:
            str: The Mermaid representation of the workflow.
        """
        app = self.workflow
        if xray:
            app.enable_xray()
        logger.info('Drawing Mermaid diagram for the agent workflow.')
        return app.get_graph(xray=xray).draw_mermaid()

    def retriever(self, state: GraphState) -> Dict:
        query_message = state['messages'][-1]
        query_text = query_message.content if hasattr(
            query_message, 'content',
        ) else str(query_message)

        retriever_input = RetrieverInput(query=query_text)
        results = self._retriever_service.process(input=retriever_input)
        logger.info('Retriever successfully processed the query.')
        results_str = str(results)

        return {
            'messages': results_str,
        }

    def decide_routing(self, state: GraphState) -> str:
        logger.info('STARTING DECIDE ROUTING')

        next_step = state.get('next_step')

        if next_step == 'retriever':
            return 'retriever'

        return END
