import faiss
import numpy as np
import pickle
import os
from typing import List, Dict, Any, Optional
from .base import VectorStoreAdapter

class FAISSStore(VectorStoreAdapter):
    def __init__(self, index_path: str = "faiss_index.bin", metadata_path: str = "faiss_metadata.pkl", dimension: int = 1536):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dimension = dimension
        self.index = None
        self.metadata = {} # id -> doc mapping
        self._load()

    def _load(self):
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
        
        if os.path.exists(self.metadata_path):
            with open(self.metadata_path, 'rb') as f:
                self.metadata = pickle.load(f)

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)

    async def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        vectors = [doc['embedding'] for doc in documents]
        ids = [doc.get('id', str(i)) for i, doc in enumerate(documents)] # simplified ID generation
        
        if not vectors:
            return []

        np_vectors = np.array(vectors).astype('float32')
        self.index.add(np_vectors)
        
        # Store metadata
        start_idx = self.index.ntotal - len(documents)
        for i, doc in enumerate(documents):
            # We use the integer index from FAISS as the key for now, or map it
            # For simplicity in this local version, we'll just store by integer index
            self.metadata[start_idx + i] = {
                "content": doc.get("content"),
                "metadata": doc.get("metadata")
            }
            
        self._save()
        return [str(start_idx + i) for i in range(len(documents))]

    async def search(
        self, 
        query_vector: List[float], 
        k: int = 5, 
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        if self.index.ntotal == 0:
            return []

        np_query = np.array([query_vector]).astype('float32')
        distances, indices = self.index.search(np_query, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx in self.metadata:
                doc = self.metadata[idx]
                # Basic filtering (in-memory for FAISS)
                if filter:
                    match = True
                    for key, value in filter.items():
                        if doc['metadata'].get(key) != value:
                            match = False
                            break
                    if not match:
                        continue
                
                results.append({
                    "content": doc["content"],
                    "metadata": doc["metadata"],
                    "score": float(distances[0][i]),
                    "id": str(idx)
                })
        
        return results

    async def delete(self, ids: List[str]) -> bool:
        # FAISS doesn't support easy deletion in IndexFlatL2 without rebuilding
        # For this MVP, we'll skip implementation or rebuild
        return False
