# 🤖 Agentic AI Research Assistant

A production-grade multi-agent system that autonomously researches any topic,
decomposes it into subtasks, delegates to specialised agents, and synthesises
a polished Markdown report — complete with a critique-and-revise pass.

---

## Architecture

```
User Input (topic)
      │
      ▼
┌─────────────────────────────────────────────────┐
│              ORCHESTRATOR AGENT                 │
│  • Decomposes topic into 5 subtasks             │
│  • Dispatches agents concurrently               │
│  • Synthesises final report                     │
└───┬────────┬────────┬──────────┬────────────────┘
    │        │        │          │
    ▼        ▼        ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────────┐
│Research│ │Analyst │ │Writer  │ │  Critic    │
│Agent   │ │Agent   │ │Agent   │ │  Agent     │
│        │ │        │ │        │ │            │
│Web     │ │Insight │ │Draft   │ │Score &     │
│search  │ │extract │ │report  │ │feedback    │
│+ LLM   │ │+ SWOT  │ │+revise │ │            │
└────────┘ └────────┘ └────────┘ └────────────┘
    │              │
    ▼              ▼
┌──────────┐  ┌──────────┐
│SearchTool│  │MemoryStore│
│FileTool  │  │TaskQueue │
│Calculator│  │LLMClient │
└──────────┘  └──────────┘
```

## Pipeline Steps

| Step | Agent | Action |
|------|-------|--------|
| 1 | Orchestrator | Decomposes topic into 5 focused subtasks |
| 2 | Researcher × 5 | Concurrent search + LLM synthesis per subtask |
| 3 | Analyst | Extracts insights, trends, challenges |
| 4 | Writer | Drafts structured Markdown report |
| 5 | Critic | Scores and provides revision notes |
| 6 | Writer | Revises draft based on critique |
| 7 | Orchestrator | Saves final report |

---

## Project Structure

```
agentic-ai-research/
│
├── main.py                    # CLI entry point
├── dashboard.html             # Interactive web UI
├── config.ini                 # App configuration
├── .env.example               # Environment variable template
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py          # Abstract base class
│   ├── orchestrator.py        # Master coordinator
│   ├── researcher_agent.py    # Information gathering
│   ├── analyst_agent.py       # Insight extraction
│   ├── writer_agent.py        # Report drafting + revision
│   └── critic_agent.py        # Quality assurance
│
├── tools/
│   ├── __init__.py
│   ├── search_tool.py         # Web search (mock + live stubs)
│   ├── calculator_tool.py     # Safe arithmetic evaluator
│   └── file_tool.py           # Read/write workspace files
│
├── utils/
│   ├── __init__.py
│   ├── llm_client.py          # Unified LLM interface (OpenAI + mock)
│   ├── task_queue.py          # Async priority task queue
│   ├── memory_store.py        # Persistent agent memory
│   ├── retry.py               # Exponential-backoff decorator
│   └── logging_config.py      # Structured logging setup
│
├── tests/
│   ├── __init__.py
│   └── test_agents.py         # Full test suite
│
├── reports/                   # Generated Markdown reports
│   └── quantum_computing_sample_report.md
│
├── memory/                    # Persisted agent memory (auto-created)
├── logs/                      # Log files (auto-created)
└── workspace/                 # Agent file workspace (auto-created)
```

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/your-org/agentic-ai-research.git
cd agentic-ai-research
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

> **No API key?** The system ships with a `MockLLMClient` that returns
> realistic placeholder responses so you can explore the architecture
> without any credentials.

### 3. Run CLI

```bash
python main.py
```

### 4. Open dashboard

Open `dashboard.html` in any modern browser for the interactive UI.

---

## Configuration

Edit `config.ini` to tune behaviour:

```ini
[agents]
max_subtasks      = 6       # How many research threads to spawn
parallel_research = true    # Run subtasks concurrently
enable_critique   = true    # Apply critique-revise pass

[search]
provider    = mock          # mock | tavily | serper | bing
num_results = 4

[llm]
provider    = openai
model       = gpt-4o
temperature = 0.7
```

---

## Swapping the LLM Provider

The `LLMClient` in `utils/llm_client.py` is a thin adapter.
To use Anthropic Claude instead of OpenAI:

```python
import anthropic

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
msg = client.messages.create(
    model="claude-opus-4-20250514",
    max_tokens=2048,
    messages=messages
)
return msg.content[0].text
```

---

## Connecting a Real Search API

In `tools/search_tool.py`, implement `_live_search`:

```python
# Tavily example
import httpx

async def _live_search(self, query, n):
    async with httpx.AsyncClient() as c:
        r = await c.post(
            "https://api.tavily.com/search",
            json={"query": query, "max_results": n},
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return r.json()["results"]
```

Set `TAVILY_API_KEY` in `.env` and update `config.ini` → `provider = tavily`.

---

## Running Tests

```bash
pytest tests/ -v
# or with coverage
pytest tests/ -v --cov=. --cov-report=term-missing
```

Expected: **20 tests passing**

---

## Extending the System

### Add a new agent

1. Create `agents/my_agent.py` inheriting from `BaseAgent`
2. Implement the `async run(task, context)` method
3. Instantiate it in `OrchestratorAgent.__init__`
4. Call it at the appropriate pipeline step

### Add a new tool

1. Create `tools/my_tool.py`
2. Import and attach to the relevant agent
3. Call via `await self.my_tool.some_method()`

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Async throughout | Concurrent research tasks reduce wall-clock time |
| Mock fallback | System usable without API credentials |
| Critic-revise loop | Single revision pass balances quality vs. latency |
| Keyword memory retrieval | No vector DB dependency; swap to FAISS/Chroma easily |
| Priority task queue | Future-proofs for real-time prioritisation |

---

## Roadmap

- [ ] Streaming output (token-by-token report generation)
- [ ] Real vector memory with Chroma / FAISS
- [ ] Multi-turn conversation over previous reports
- [ ] Plugin registry for custom agent types
- [ ] REST API (`FastAPI`) for programmatic access
- [ ] Docker / docker-compose packaging
- [ ] Evaluation harness for report quality benchmarking

---

## License

MIT — see `LICENSE` for details.
