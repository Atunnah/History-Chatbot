from __future__ import annotations

import uuid
from typing import List
from typing import Optional

from langgraph.graph.message import MessagesState
from pydantic import Field


class GraphState(MessagesState):
    next_step: str = Field(description='The next step of the graph')
    conversation_id: Optional[uuid.UUID] = Field(
        description='User ID or Session ID',
    )
    history: List[dict] = Field(
        description='History of messages in the conversation',
    )
