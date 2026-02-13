from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from app.models.state import AgentState
from app.db.vector_store import get_vector_store
from app.core.config import settings

from langchain_xai import ChatXAI

# Initialize LLM
llm = ChatXAI(model="grok-4-fast", xai_api_key=settings.GROK_API_KEY)

class RouteQuery(BaseModel):
    """Route a user query to the most relevant datasource."""
    datasource: str = Field(
        ...,
        description="Given a user question choose to route it to web_search or a vectorstore.",
        enum=["vectorstore", "general"]
    )

def route_question(state: AgentState):
    """
    Route question to vectorstore or general generation.
    """
    print("---ROUTE QUESTION---")
    question = state["question"]
    
    structured_llm_router = llm.with_structured_output(RouteQuery)
    
    system = """You are an expert at routing user questions to a vectorstore or general conversation.
    The vectorstore contains documents related to life insurance policies.
    Use the vectorstore for questions on these topics.
    For greetings, chitchat, or general questions not about insurance, route to general."""
    
    route_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system),
            ("human", "{question}"),
        ]
    )
    
    router = route_prompt | structured_llm_router
    source = router.invoke({"question": question})
    
    if source.datasource == "vectorstore":
        print("---ROUTE: VECTORSTORE---")
        return "retrieve"
    else:
        print("---ROUTE: GENERAL---")
        return "generate"

def retrieve(state: AgentState):
    """
    Retrieve documents from vector store
    """
    print("---RETRIEVE---")
    question = state["question"]
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    documents = retriever.invoke(question)
    return {"documents": documents, "question": question}

def grade_documents(state: AgentState):
    """
    Determines whether the retrieved documents are relevant to the question.
    """
    print("---CHECK RELEVANCE---")
    question = state["question"]
    documents = state["documents"]

    # Data model for grading
    class Grade(BaseModel):
        """Binary score for relevance check."""
        binary_score: str = Field(description="Relevance score 'yes' or 'no'")

    structured_llm_grader = llm.with_structured_output(Grade)

    system = """You are a grader assessing relevance of a retrieved document to a user question. \n 
        If the document contains keyword(s) or semantic meaning related to the user question, grade it as relevant. \n
        Give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."""
    
    grade_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system),
            ("human", "Retrieved document: \n\n {document} \n\n User question: {question}"),
        ]
    )

    grader = grade_prompt | structured_llm_grader
    
    filtered_docs = []
    for d in documents:
        score = grader.invoke({"question": question, "document": d.page_content})
        grade = score.binary_score
        if grade == "yes":
            print("---GRADE: DOCUMENT RELEVANT---")
            filtered_docs.append(d)
        else:
            print("---GRADE: DOCUMENT NOT RELEVANT---")
            continue
            
    return {"documents": filtered_docs, "question": question}

def generate(state: AgentState):
    """
    Generate answer
    """
    print("---GENERATE---")
    question = state["question"]
    documents = state.get("documents", [])
    
    if not documents:
        # General Chat / Greeting
        print("---GENERATE: GENERAL---")
        system = "You are a Helpful Insurance Advisor. Answer the user's question politely and concisely."
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system),
                ("human", "{question}"),
            ]
        )
        chain = prompt | llm
        generation = chain.invoke({"question": question})
        return {"documents": [], "question": question, "generation": generation}
    
    # RAG Generation
    print("---GENERATE: RAG---")
    system = """You are a Helpful Insurance Advisor. Use the following pieces of retrieved context to answer the question. 
    If you don't know the answer, just say that you don't know. Use three sentences maximum and keep the answer concise.
    Always include the source of your information in the format [Source: filename].
    """
    
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system),
            ("human", "Question: {question} \n\n Context: {context}"),
        ]
    )
    
    # Chain
    rag_chain = prompt | llm
    
    # Format context
    context = "\n\n".join([f"Content: {d.page_content}\nSource: {d.metadata.get('source', 'Unknown')}" for d in documents])
    
    generation = rag_chain.invoke({"context": context, "question": question})
    return {"documents": documents, "question": question, "generation": generation}
