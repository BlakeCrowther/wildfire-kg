from typing import Any

from langchain_core.messages import (
    AIMessage,
    FunctionMessage,
    HumanMessage,
    SystemMessage,
)
from langgraph.graph import StateGraph
from pydantic import BaseModel, Field


class State(BaseModel):
    """State of the conversation."""

    messages: list[HumanMessage | AIMessage | SystemMessage | FunctionMessage] = Field(
        default_factory=list
    )
    user_query: str | None = None
    response: str | None = None
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ConversationGraph(StateGraph):
    """Graph for managing conversation state."""

    def __init__(self):
        super().__init__(State)
