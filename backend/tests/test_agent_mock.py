import pytest
from unittest.mock import MagicMock, patch
from app.agent.graph import app
from app.models.state import AgentState
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

@pytest.mark.asyncio
async def test_agent_flow_mock():
    # Mock the nodes
    with patch("app.agent.nodes.get_vector_store") as mock_get_vs, \
         patch("app.agent.nodes.llm") as mock_llm:
        
        # Mock Retriever
        mock_retriever = MagicMock()
        mock_retriever.invoke.return_value = [
            Document(page_content="Term Life Insurance is good.", metadata={"source": "term_life.md"})
        ]
        mock_vs = MagicMock()
        mock_vs.as_retriever.return_value = mock_retriever
        mock_get_vs.return_value = mock_vs

        # Mock LLM for Grading (Structured Output)
        # This is tricky because we use with_structured_output.
        # We can mock the chain invocation in grade_documents.
        
        # Instead of deep mocking, let's mock the node functions directly if possible, 
        # but we want to test the graph.
        # The graph calls the functions in nodes.py.
        # So patching app.agent.nodes.retrieve etc would work, but we want to test the logic inside nodes if possible.
        
        # Let's mock the LLM responses.
        # For grading:
        mock_llm.with_structured_output.return_value.invoke.return_value.binary_score = "yes"
        
        # For generation:
        mock_llm.invoke.return_value = AIMessage(content="Term Life is good. [Source: term_life.md]")

        inputs = {"question": "What is Term Life?"}
        result = await app.ainvoke(inputs)
        
        assert result is not None
        assert "generation" in result
        # We expect the generation to be the AIMessage content or similar
        # In nodes.py: generation = rag_chain.invoke(...) -> returns AIMessage
        # return {"generation": generation}
        # So result["generation"] is AIMessage
        assert "Term Life" in result["generation"].content
