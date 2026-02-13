from langgraph.graph import StateGraph, END
from app.models.state import AgentState
from app.agent.nodes import retrieve, grade_documents, generate, route_question

def build_graph():
    workflow = StateGraph(AgentState)

    # Define the nodes
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("grade_documents", grade_documents)
    workflow.add_node("generate", generate)

    # Build graph
    workflow.set_conditional_entry_point(
        route_question,
        {
            "retrieve": "retrieve",
            "generate": "generate",
        },
    )
    workflow.add_edge("retrieve", "grade_documents")
    workflow.add_edge("grade_documents", "generate")
    workflow.add_edge("generate", END)

    # Compile
    app = workflow.compile()
    return app

app = build_graph()
