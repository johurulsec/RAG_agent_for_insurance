from fastapi import FastAPI
from app.agent.graph import app as agent_app
from app.models.state import AgentState

app = FastAPI(title="Life Insurance Support Assistant")

@app.get("/")
async def root():
    return {"message": "Life Insurance Support Assistant API"}

@app.post("/chat")
async def chat(input_data: dict):
    """
    Endpoint to invoke the agent.
    Input: {"question": "your question"}
    """
    question = input_data.get("question")
    inputs = {"question": question}
    result = await agent_app.ainvoke(inputs)
    return {"answer": result["generation"].content}

@app.post("/chat/stream")
async def chat_stream(input_data: dict):
    """
    Stream the agent's response.
    """
    from fastapi.responses import StreamingResponse
    
    question = input_data.get("question")
    inputs = {"question": question}
    
    async def event_generator():
        async for event in agent_app.astream_events(inputs, version="v1"):
            kind = event["event"]
            if kind == "on_chat_model_stream":
                # Filter for the 'generate' node to avoid streaming grader output
                if event.get("metadata", {}).get("langgraph_node") == "generate":
                    content = event["data"]["chunk"].content
                    if content:
                        yield content

    return StreamingResponse(event_generator(), media_type="text/plain")
