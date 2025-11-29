import os
from .base import VectorStoreAdapter
from .faiss_store import FAISSStore

def get_vector_store() -> VectorStoreAdapter:
    store_type = os.getenv("VECTOR_STORE_TYPE", "FAISS")
    
    if store_type == "FAISS":
        return FAISSStore(
            index_path=os.getenv("FAISS_INDEX_PATH", "/app/data/faiss_index.bin"),
            metadata_path=os.getenv("FAISS_METADATA_PATH", "/app/data/faiss_metadata.pkl")
        )
    # elif store_type == "PINECONE":
    #     return PineconeStore(...)
    else:
        raise ValueError(f"Unsupported vector store type: {store_type}")
