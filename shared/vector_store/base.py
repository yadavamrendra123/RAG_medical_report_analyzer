from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class VectorStoreAdapter(ABC):
    @abstractmethod
    async def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """
        Add documents to the vector store.
        documents: List of dicts with 'content', 'metadata', and 'embedding' (optional if store handles it, but we'll pass vectors).
        Returns list of IDs.
        """
        pass

    @abstractmethod
    async def search(
        self, 
        query_vector: List[float], 
        k: int = 5, 
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        Returns list of dicts with 'content', 'metadata', 'score'.
        """
        pass

    @abstractmethod
    async def delete(self, ids: List[str]) -> bool:
        """
        Delete documents by ID.
        """
        pass
