"""LangGraph agent: state definition, graph construction, and query runner."""

from collections.abc import Sequence
from typing import Annotated

from graphiti_core import Graphiti
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode
from typing_extensions import (
    TypedDict,  # required by LangGraph ecosystem — do not change to typing.TypedDict
)

from Agent.prompt import SYSTEM_PROMPT, get_model
from Agent.tools import graphiti_tools, set_graphiti_client


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


def create_agent_graph() -> CompiledStateGraph:
    """Build and compile the LangGraph agent graph."""
    model = get_model().bind_tools(graphiti_tools)

    async def call_model(state: AgentState) -> dict[str, list[BaseMessage]]:
        messages = state["messages"]
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        response = await model.ainvoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState) -> str:
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(graphiti_tools))
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    workflow.add_edge("tools", "agent")

    return workflow.compile()


# Lazy singleton: graph is built on first call to graphiti_agent(), not at import time.
_agent_graph: CompiledStateGraph | None = None


def graphiti_agent() -> CompiledStateGraph:
    """Return the compiled agent graph, building it on first call."""
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = create_agent_graph()
    return _agent_graph


async def run_query(graphiti_client: Graphiti, query: str) -> str:
    """Execute a single query against the knowledge graph via the agent."""
    set_graphiti_client(graphiti_client)

    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=query)]
    result = await graphiti_agent().ainvoke({"messages": messages})

    for message in reversed(result["messages"]):
        if isinstance(message, AIMessage) and message.content:
            return message.content

    return "No response"
