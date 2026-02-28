<div align="center">

# 🕰️ TemporalRAG

**Query and update a knowledge graph that remembers how facts change over time.**

[![Python](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0-green?logo=langchain)](https://github.com/langchain-ai/langgraph)
[![Graphiti](https://img.shields.io/badge/Graphiti-0.28-blue)](https://github.com/getzep/graphiti)
[![Neo4j](https://img.shields.io/badge/Neo4j-Graph_DB-008CC1?logo=neo4j)](https://neo4j.com/)
[![UV](https://img.shields.io/badge/UV-package_manager-DE5FE9)](https://github.com/astral-sh/uv)

</div>

---

## 🤔 Why TemporalRAG?

Standard RAG retrieves documents — it has no concept of *when* facts were true or how they've evolved. **TemporalRAG** solves this by pairing an LLM agent with a temporal knowledge graph, where every fact carries a timestamp and update history.

| Problem | Standard RAG | TemporalRAG |
|---------|-------------|-------------|
| "What is her *current* role?" | Returns all mentions, old and new | Returns the most recent state |
| "Who led the project *in 2022*?" | May hallucinate or miss context | Queries the graph at that point in time |
| "Update her title" | Appends a new document | Integrates the change, marking the old fact as superseded |
| Contradictory facts over time | Confused — both facts retrieved | Resolved — graph tracks which is current |

### Who is this for?

- **AI engineers** exploring temporal context and knowledge-graph-backed RAG
- **Researchers** building systems where facts evolve (people, organisations, projects, events)
- **Developers** learning how to combine LangGraph agents with structured memory stores

---

## 🏗️ Architecture

```
User query
    │
    ▼
┌──────────────────────────────┐
│       LangGraph Agent        │
│  (StateGraph + tool-calling) │
└────────────┬─────────────────┘
             │ calls
    ┌────────┴────────┐
    │                 │
    ▼                 ▼
search_graphiti   add_episode_to_graphiti
    │                 │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │    Graphiti     │  ← temporal knowledge graph
    │  (graphiti-core)│    entity & relationship extraction
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │      Neo4j      │  ← graph database with timestamps
    └─────────────────┘
```

---

## ⚡ Tech Stack

| Component | Library | Role |
|-----------|---------|------|
| Knowledge graph | [Graphiti](https://github.com/getzep/graphiti) `0.28` | Temporal entity/relationship storage |
| Agent framework | [LangGraph](https://github.com/langchain-ai/langgraph) `1.0` | Stateful tool-calling loop |
| LLM client | [LangChain OpenAI](https://github.com/langchain-ai/langchain) `1.1` | GPT-4o-mini / any OpenAI model |
| Graph database | [Neo4j](https://neo4j.com/) | Persistent graph storage |
| Package manager | [UV](https://github.com/astral-sh/uv) | Fast, lock-file-based installs |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- A running Neo4j instance ([Neo4j Desktop](https://neo4j.com/download/) or Docker)
- An OpenAI API key

### 1. Install dependencies

```bash
# Recommended — fast, reproducible
uv sync

# Alternative
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password_here

OPENAI_API_KEY=sk-your_openai_api_key_here
LLM_MODEL=gpt-4o-mini   # optional — defaults to gpt-4o-mini
```

### 3. Ingest sample episodes

```bash
uv run python ingestion.py
```

Loads 12 episodes into the graph: Dr. Sarah Chen's career progression, a Pacific deep-sea expedition, species discoveries, and funding changes — all timestamped and interlinked.

### 4. Run the interactive notebook

```bash
uv run jupyter lab main.ipynb
```

---

## 📁 Project Structure

```
temporal_rag/
├── config.py          # Neo4j + LLM client config (single authoritative load_dotenv)
├── episodes.py        # 12 sample episodes (text + JSON types)
├── ingestion.py       # Builds graph indices and ingests episodes
├── main.ipynb         # Interactive demo notebook
├── Agent/
│   ├── __init__.py    # Public API: graphiti_agent, run_query, create_agent_graph
│   ├── agent.py       # LangGraph graph definition + lazy singleton + run_query()
│   ├── prompt.py      # System prompt and ChatOpenAI model factory
│   └── tools.py       # search_graphiti and add_episode_to_graphiti tools
├── pyproject.toml     # Pinned dependencies + ruff config (UV)
├── requirements.txt   # Same pinned versions for pip compatibility
└── .env.example       # Environment variable template
```

---

## 💡 Example Queries

Once the notebook is running, try these to see temporal reasoning in action:

```python
# Retrieval — returns current state
"What is the current role of Dr. Sarah Chen?"

# Point-in-time — graph resolves the correct historical fact
"Where was Dr. Chen based in 2020?"

# Cross-entity — traverses relationships
"Who commands the Ocean Explorer and how long have they been captain?"

# Update — agent writes a new episode and integrates the change
"Add a new episode: In July 2024, a new species was discovered near the Mariana Trench."
```

---

## 🛠️ Using the Agent in Your Own Code

```python
from graphiti_core import Graphiti
from Agent import run_query
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, LLM_CLIENT

graphiti = Graphiti(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, LLM_CLIENT)
await graphiti.build_indices_and_constraints()

response = await run_query(graphiti, "What is the expedition's current status?")
print(response)

await graphiti.close()
```

---

## 📄 License

MIT
