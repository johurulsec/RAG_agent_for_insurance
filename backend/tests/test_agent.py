import pytest
from app.agent.graph import app
from app.models.state import AgentState

@pytest.mark.asyncio
async def test_agent_term_life():
    inputs = {"question": "What is Term Life Insurance?"}
    result = await app.ainvoke(inputs)
    assert "Term Life Insurance" in result["generation"]
    assert "coverage" in result["generation"]

@pytest.mark.asyncio
async def test_agent_exclusions():
    inputs = {"question": "Is skydiving covered?"}
    result = await app.ainvoke(inputs)
    assert "skydiving" in result["generation"].lower() or "excluded" in result["generation"].lower()
