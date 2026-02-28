"""Model and prompt configuration for the LangGraph agent."""

import os

from langchain_openai import ChatOpenAI

# load_dotenv() omitted — config.py is always imported first and owns env loading.

SYSTEM_PROMPT = """You are a helpful assistant with access to a temporal knowledge graph.
Use search_graphiti to find information.
Use add_episode_to_graphiti to add new information.
Be concise and helpful."""


def get_model() -> ChatOpenAI:
    return ChatOpenAI(
        model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
    )
