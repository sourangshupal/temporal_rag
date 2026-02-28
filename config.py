"""Neo4j and LLM configuration.

Single authoritative load_dotenv() call for the entire project.
All other modules that previously called load_dotenv() are safe to omit it
because config.py is always imported first via ingestion.py or Agent/agent.py.
"""

import os

from dotenv import load_dotenv
from graphiti_core.llm_client import LLMConfig, OpenAIClient

load_dotenv()

NEO4J_URI: str | None = os.getenv("NEO4J_URI")
NEO4J_USER: str | None = os.getenv("NEO4J_USER")
NEO4J_PASSWORD: str | None = os.getenv("NEO4J_PASSWORD")

LLM_CLIENT = OpenAIClient(
    config=LLMConfig(
        model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
    )
)
