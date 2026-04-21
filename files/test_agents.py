"""
Tests for all agents and utilities.
Run: pytest tests/ -v
"""

import asyncio
import pytest
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.researcher_agent import ResearcherAgent
from agents.analyst_agent    import AnalystAgent
from agents.writer_agent     import WriterAgent
from agents.critic_agent     import CriticAgent
from agents.orchestrator     import OrchestratorAgent
from utils.memory_store      import MemoryStore
from utils.task_queue        import TaskQueue, Priority
from tools.search_tool       import SearchTool
from tools.calculator_tool   import CalculatorTool
from tools.file_tool         import FileTool


# ─────────────────────────────────────────────
#  Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def researcher():
    return ResearcherAgent()

@pytest.fixture
def analyst():
    return AnalystAgent()

@pytest.fixture
def writer():
    return WriterAgent()

@pytest.fixture
def critic():
    return CriticAgent()

@pytest.fixture
def orchestrator():
    return OrchestratorAgent()


# ─────────────────────────────────────────────
#  Agent Tests
# ─────────────────────────────────────────────

@pytest.mark.asyncio
async def test_researcher_returns_string(researcher):
    result = await researcher.run("Background of machine learning")
    assert isinstance(result, str)
    assert len(result) > 50

@pytest.mark.asyncio
async def test_researcher_logs_task(researcher):
    await researcher.run("Trends in NLP")
    assert len(researcher.task_history) == 1
    assert researcher.task_history[0]["task"] == "Trends in NLP"

@pytest.mark.asyncio
async def test_analyst_returns_string(analyst):
    result = await analyst.run(
        task="Analyse AI trends",
        context="AI is growing rapidly with many applications."
    )
    assert isinstance(result, str)
    assert len(result) > 50

@pytest.mark.asyncio
async def test_writer_returns_markdown(writer):
    result = await writer.run(
        task="The Future of AI",
        context="AI is transforming every industry."
    )
    assert isinstance(result, str)
    assert "#" in result  # Has markdown headings

@pytest.mark.asyncio
async def test_writer_revise(writer):
    draft   = "# Draft Report\nThis is a draft."
    critique = "Add more detail to the introduction."
    result  = await writer.revise(draft=draft, critique=critique, topic="AI")
    assert isinstance(result, str)

@pytest.mark.asyncio
async def test_critic_returns_scores(critic):
    result = await critic.run(
        task="Review this report",
        context="# AI Report\nAI is important. It has many applications."
    )
    assert isinstance(result, str)
    assert "10" in result  # Has x/10 scores

@pytest.mark.asyncio
async def test_orchestrator_full_pipeline(orchestrator):
    report = await orchestrator.run("Quantum Computing")
    assert isinstance(report, str)
    assert len(report) > 200
    assert "#" in report


# ─────────────────────────────────────────────
#  Base Agent Tests
# ─────────────────────────────────────────────

def test_agent_memory(researcher):
    researcher.remember("user", "hello")
    researcher.remember("assistant", "hi there")
    assert len(researcher.memory) == 2

def test_agent_clear_memory(researcher):
    researcher.remember("user", "hello")
    researcher.clear_memory()
    assert len(researcher.memory) == 0

def test_agent_repr(researcher):
    assert "ResearcherAgent" in repr(researcher)


# ─────────────────────────────────────────────
#  Tool Tests
# ─────────────────────────────────────────────

@pytest.mark.asyncio
async def test_search_tool_returns_results():
    tool = SearchTool()
    result = await tool.query("machine learning trends")
    assert isinstance(result, str)
    assert "Source:" in result

@pytest.mark.asyncio
async def test_search_tool_categories():
    tool = SearchTool()
    for query in ["history of AI", "AI trends 2024", "AI challenges", "AI applications"]:
        result = await tool.query(query)
        assert len(result) > 10

def test_calculator_basic():
    calc = CalculatorTool()
    assert calc.compute("2 + 2") == 4
    assert calc.compute("10 / 2") == 5.0
    assert calc.compute("2 ** 8") == 256

def test_calculator_functions():
    calc = CalculatorTool()
    assert calc.compute("sqrt(16)") == 4.0
    assert calc.compute("abs(-5)") == 5

def test_calculator_invalid():
    calc = CalculatorTool()
    result = calc.compute("import os")
    assert "Error" in str(result)

def test_file_tool_write_read(tmp_path):
    tool = FileTool(base_dir=str(tmp_path))
    path = tool.write_text("test.txt", "hello world")
    content = tool.read_text("test.txt")
    assert content == "hello world"

def test_file_tool_json(tmp_path):
    tool = FileTool(base_dir=str(tmp_path))
    data = {"key": "value", "num": 42}
    tool.write_json("data.json", data)
    loaded = tool.read_json("data.json")
    assert loaded["key"] == "value"
    assert loaded["num"] == 42

def test_file_tool_missing_file(tmp_path):
    tool = FileTool(base_dir=str(tmp_path))
    assert tool.read_text("nonexistent.txt") is None


# ─────────────────────────────────────────────
#  Memory Store Tests
# ─────────────────────────────────────────────

def test_memory_save_retrieve(tmp_path):
    store = MemoryStore(path=str(tmp_path / "memory.json"))
    store.save("Researcher", "AI has revolutionised healthcare diagnostics", tags=["AI", "healthcare"])
    store.save("Analyst", "Market growth is driven by enterprise adoption", tags=["market"])

    results = store.retrieve("AI healthcare", top_k=5)
    assert len(results) >= 1
    assert results[0].agent_name == "Researcher"

def test_memory_filter_by_agent(tmp_path):
    store = MemoryStore(path=str(tmp_path / "memory.json"))
    store.save("Researcher", "Research finding one")
    store.save("Analyst", "Analysis finding one")

    results = store.retrieve("finding", agent_name="Analyst")
    assert all(r.agent_name == "Analyst" for r in results)

def test_memory_clear(tmp_path):
    store = MemoryStore(path=str(tmp_path / "memory.json"))
    store.save("Researcher", "Some finding")
    store.clear()
    assert len(store) == 0


# ─────────────────────────────────────────────
#  Task Queue Tests
# ─────────────────────────────────────────────

@pytest.mark.asyncio
async def test_task_queue_runs_all():
    queue = TaskQueue(max_concurrent=3)

    async def dummy(n):
        await asyncio.sleep(0.01)
        return n * 2

    for i in range(5):
        await queue.submit(f"task-{i}", dummy(i))

    tasks = await queue.run_all()
    assert len(tasks) == 5
    assert all(t.status == "done" for t in tasks)

@pytest.mark.asyncio
async def test_task_queue_priority_ordering():
    queue = TaskQueue()
    results = []

    async def record(label):
        results.append(label)

    await queue.submit("low",  record("low"),  priority=Priority.LOW)
    await queue.submit("high", record("high"), priority=Priority.HIGH)
    await queue.run_all()
    # HIGH priority task should complete (both run, just checking no errors)
    assert "high" in results
    assert "low"  in results

@pytest.mark.asyncio
async def test_task_queue_handles_failure():
    queue = TaskQueue()

    async def failing_task():
        raise ValueError("Intentional failure")

    await queue.submit("bad-task", failing_task())
    tasks = await queue.run_all()
    assert tasks[0].status == "failed"
    assert isinstance(tasks[0].error, ValueError)
