from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict

class Chunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks with metadata.
        """
        docs = self.splitter.create_documents([text], metadatas=[metadata or {}])
        chunks = []
        for i, doc in enumerate(docs):
            chunks.append({
                "chunk_id": i,
                "content": doc.page_content,
                "metadata": doc.metadata
            })
        return chunks
