# Life Insurance Support Assistant

A **Context-Aware Policy Advisor** that assists users with life insurance inquiries using a **RAG (Retrieval-Augmented Generation)** pipeline orchestrated by **LangGraph**.

## 🚀 Features
- **Smart Routing**: Intelligently routes queries between general chitchat and policy retrieval.
- **RAG Pipeline**: Retrieves policy details from local vector database. Knowledgebase of vector databse has been created using data folder's files.
- **LangGraph Orchestration**: Manages the stateful flow of retrieval, grading, and generation.
- **Streaming UI**: Chainlit interface with step-by-step visualization.
- **Streaming API**: FastAPI endpoint for streaming responses token-by-token.
- **Local Embeddings**: Uses **FastEmbed** to run embeddings locally, removing external dependencies for vectorization.

## 🛠️ Tech Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Language** | Python 3.12+ | Core programming language. |
| **Package Manager** | `uv` | Fast Python package installer and resolver. |
| **Orchestration** | LangGraph | Stateful, multi-actor agent orchestration. |
| **LLM Framework** | LangChain | Interface for LLMs and chains. |
| **LLM Provider** | xAI (Grok) | Uses `grok-4-fast` for high-speed inference. |
| **Vector DB** | ChromaDB | Local vector storage for document embeddings. |
| **Embeddings** | FastEmbed | `BAAI/bge-small-en-v1.5` (Local, CPU-friendly). |
| **Backend** | FastAPI | High-performance Async API. |
| **Frontend** | Chainlit | Conversational UI for Python agents. |

## 🏗️ System Design

The agent follows a conditional workflow designed to optimize for speed and accuracy:

```mermaid
graph TD
    Start([User Query]) --> Router{Router}
    Router -- "General/Greeting" --> Generate[Generate Answer]
    Router -- "Policy Question" --> Retrieve[Retrieve Docs]
    Retrieve --> Grade[Grade Relevance]
    Grade -- "Relevant" --> Generate
    Grade -- "Irrelevant" --> Generate
    Generate --> End([Final Response])
```

1.  **Router**: An LLM call classifies the user's intent.
    *   *General*: Skips retrieval for greetings or general questions (e.g., "Hi").
    *   *Vectorstore*: Proceeds to RAG for insurance-specific queries.
2.  **Retrieve**: Fetches the top 3 most similar document chunks from ChromaDB.
3.  **Grade**: An LLM grader evaluates if the retrieved documents are relevant to the query.
4.  **Generate**: The LLM synthesizes an answer using the retrieved context (if available) or general knowledge.

## 📂 Repository Architecture

```text
life-insurance-agent/
├── backend/
│   ├── app/
│   │   ├── agent/          # LangGraph logic
│   │   │   ├── graph.py    # StateGraph definition
│   │   │   └── nodes.py    # Node functions (retrieve, grade, generate)
│   │   ├── core/           # Configuration (env vars)
│   │   ├── db/             # Vector store setup
│   │   ├── models/         # Pydantic state models
│   │   └── main.py         # FastAPI entry point
│   ├── data/               # Source policy documents (.md)
│   ├── ingest.py           # Script to ingest data into ChromaDB
│   └── verify_api.py       # End-to-end API test script
├── frontend/
│   └── ui.py               # Chainlit application entry point
├── docker-compose.yml      # Container orchestration
├── pyproject.toml          # Project dependencies
└── README.md               # Documentation
```

## ⚡ Setup & Usage

### 1. Prerequisites
*   Python 3.10+
*   `uv` installed (`pip install uv`)
*   `GROK_API_KEY` from xAI.

### 2. Installation
```bash
# Install dependencies
uv sync
```

### 3. Environment
Create a `.env` file in `insurance-rag-agent/` (root):
```env
GROK_API_KEY=your_xai_api_key_here
CHROMA_DB_DIR=backend/chroma_db
```

### 4. Data Ingestion
Ingest the policy documents into the local vector store:
```bash
uv run python backend/ingest.py
```

### 5. Run the Application

> [!IMPORTANT]
> **All commands must be run from the `insurance-rag-agent` directory.**
> ```bash
> cd insurance-rag-agent
> ```

#### Option A: Run Backend API
Run from the project root:
```bash
# Set PYTHONPATH to include the backend directory so 'app' module is found
PYTHONPATH=backend uv run uvicorn app.main:app --reload --port 8000
```
*   **API Docs**: `http://localhost:8000/docs`
*   **Standard Chat**: `POST /chat`
*   **Streaming Chat**: `POST /chat/stream`

#### Option B: Run Frontend UI
Open a new terminal, navigate to the project root, and run:
```bash
# PYTHONPATH=. ensures the current directory is in path for local imports
PYTHONPATH=. uv run chainlit run frontend/ui.py -w --port 8001
```
*   **Access UI**: `http://localhost:8001`

### 6. Docker Usage

You can also run the application using Docker.

#### Build the Image
```bash
docker build -t insurance-agent .
```

#### Run the Container
```bash
# Run Backend
docker run -p 8000:8000 --env-file .env insurance-agent

# Run Frontend (override command)
docker run -p 8001:8001 --env-file .env insurance-agent \
    uv run chainlit run frontend/ui.py -w --port 8001 --host 0.0.0.0
```

## 🔧 Troubleshooting

### Port Already in Use
If you see `[Errno 48] Address already in use`:
```bash
# Find and kill the process
lsof -ti :8000 | xargs kill -9
lsof -ti :8001 | xargs kill -9
```

### ModuleNotFoundError
Always run commands from the `life-insurance-agent` root directory. If running the frontend, ensure `PYTHONPATH=.` is prepended to the command.
