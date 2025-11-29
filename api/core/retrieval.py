from shared.vector_store.factory import get_vector_store
from shared.vector_store.base import VectorStoreAdapter
from langchain_openai import OpenAIEmbeddings
import os
from typing import List, Dict, Any

class RetrievalService:
    def __init__(self):
        self.vector_store = get_vector_store()
        self.embedder = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )

    async def retrieve(self, query: str, filters: Dict[str, Any] = None, k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.
        """
        # 1. Embed query
        query_vector = self.embedder.embed_query(query)
        
        # 2. Vector Search
        results = await self.vector_store.search(query_vector, k=k, filter=filters)
        
        # 3. Re-ranking (Optional / Future)
        # We could use a cross-encoder here to re-rank results
        
        return results
