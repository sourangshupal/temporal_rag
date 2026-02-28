"""LangGraph tools for searching and updating the Graphiti knowledge graph."""

import json
from datetime import UTC, datetime
from typing import Annotated

from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType
from langchain_core.tools import tool

_graphiti_client: Graphiti | None = None


def set_graphiti_client(client: Graphiti) -> None:
    global _graphiti_client
    _graphiti_client = client


def get_graphiti_client() -> Graphiti | None:
    return _graphiti_client


@tool
async def search_graphiti(query: Annotated[str, "Search query for the knowledge graph"]) -> str:
    """Search the Graphiti knowledge graph for relevant facts and information."""
    client = get_graphiti_client()
    if client is None:
        return "Error: Graphiti client not initialized"

    results = await client.search(query)

    if not results:
        return "No results found"

    facts = [{"fact": result.fact, "uuid": result.uuid} for result in results]
    return json.dumps(facts, indent=2)


@tool
async def add_episode_to_graphiti(
    name: Annotated[str, "Name of the episode"],
    content: Annotated[str, "Content of the episode to add"],
) -> str:
    """Add a new episode to the Graphiti knowledge graph."""
    client = get_graphiti_client()
    if client is None:
        return "Error: Graphiti client not initialized"

    await client.add_episode(
        name=name,
        episode_body=content,
        source_description="Agent update",
        reference_time=datetime.now(UTC),
        source=EpisodeType.text,
    )
    return f"Successfully added episode: {name}"


graphiti_tools = [search_graphiti, add_episode_to_graphiti]
