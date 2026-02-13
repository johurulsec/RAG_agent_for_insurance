import os
import sys
from pathlib import Path

# Add the backend directory to sys.path to allow imports from app
sys.path.append(str(Path(__file__).parent))

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from app.db.vector_store import get_vector_store
from app.core.config import settings

def ingest_data():
    print("Starting ingestion...")
    
    data_path = Path(__file__).parent / "data"
    if not data_path.exists():
        print(f"Data directory not found: {data_path}")
        return

    # Load markdown files
    loader = DirectoryLoader(str(data_path), glob="**/*.md", loader_cls=TextLoader)
    docs = loader.load()
    print(f"Loaded {len(docs)} documents.")

    # Split by headers first (logical splitting for markdown)
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]
    markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    
    all_splits = []
    for doc in docs:
        splits = markdown_splitter.split_text(doc.page_content)
        # Add metadata back
        for split in splits:
            split.metadata.update(doc.metadata)
        all_splits.extend(splits)

    # Further split if chunks are too large
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    final_splits = text_splitter.split_documents(all_splits)
    print(f"Created {len(final_splits)} splits.")

    # Add to Vector Store
    vector_store = get_vector_store()
    vector_store.add_documents(final_splits)
    print(f"Ingested {len(final_splits)} chunks into ChromaDB at {settings.CHROMA_DB_DIR}")

if __name__ == "__main__":
    ingest_data()
