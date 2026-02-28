"""Ingestion module for adding episodes to the graph."""

import asyncio
import json
import logging
from datetime import UTC, datetime

from graphiti_core import Graphiti

from config import LLM_CLIENT, NEO4J_PASSWORD, NEO4J_URI, NEO4J_USER
from episodes import EPISODES

logger = logging.getLogger(__name__)


async def ingest_episodes(graphiti: Graphiti) -> None:
    """Add all episodes to the graph."""
    logger.info("Adding episodes to graph...")
    for i, episode in enumerate(EPISODES):
        try:
            await graphiti.add_episode(
                name=f"Expedition Episode {i + 1}",
                episode_body=(
                    episode["content"]
                    if isinstance(episode["content"], str)
                    else json.dumps(episode["content"])
                ),
                source=episode["type"],
                source_description=episode["description"],
                reference_time=datetime.now(UTC),
            )
            logger.info("Added episode: Expedition Episode %d (%s)", i + 1, episode["type"].value)
        except Exception:
            logger.exception("Error adding episode %d, skipping.", i + 1)


async def main() -> None:
    """Initialize Graphiti, build indices, and ingest episodes."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    graphiti = Graphiti(
        uri=NEO4J_URI,
        user=NEO4J_USER,
        password=NEO4J_PASSWORD,
        llm_client=LLM_CLIENT,
    )

    try:
        await graphiti.build_indices_and_constraints()
        logger.info("Graphiti indices built successfully.")

        await ingest_episodes(graphiti)
        logger.info("Episodes ingested successfully.")

    finally:
        await graphiti.close()


if __name__ == "__main__":
    asyncio.run(main())
