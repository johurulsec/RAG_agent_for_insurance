import os
from langchain_chroma import Chroma
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from app.core.config import settings

def get_vector_store():
    embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    vector_store = Chroma(
        collection_name="life_insurance_policies",
        embedding_function=embeddings,
        persist_directory=settings.CHROMA_DB_DIR,
    )
    return vector_store
