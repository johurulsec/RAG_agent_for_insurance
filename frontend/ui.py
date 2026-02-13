import chainlit as cl
import sys
from pathlib import Path

# Add backend to path so we can import the graph
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from app.agent.graph import app as agent_app

@cl.on_chat_start
async def start():
    cl.user_session.set("graph", agent_app)
    await cl.Message(content="Hello! I am your Life Insurance Support Assistant. How can I help you today?").send()

@cl.on_message
async def main(message: cl.Message):
    graph = cl.user_session.get("graph")
    inputs = {"question": message.content}
    
    msg = cl.Message(content="")
    
    # Stream the response
    async for event in graph.astream_events(inputs, version="v1"):
        kind = event["event"]
        
        if kind == "on_chain_start":
            if event["name"] == "retrieve":
                await cl.Step(name="Retrieving Policy Docs", type="tool").send()
            elif event["name"] == "grade_documents":
                await cl.Step(name="Checking Relevance", type="tool").send()
                
        elif kind == "on_chat_model_stream":
            content = event["data"]["chunk"].content
            if content:
                await msg.stream_token(content)
                
    await msg.send()
