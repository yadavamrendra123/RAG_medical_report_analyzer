from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from typing import List
import os

class Embedder:
    def __init__(self, provider: str = "openai", model_name: str = "text-embedding-3-small"):
        self.provider = provider
        if provider == "openai":
            self.embeddings = OpenAIEmbeddings(
                model=model_name,
                openai_api_key=os.getenv("OPENAI_API_KEY")
            )
        elif provider == "huggingface":
            self.embeddings = HuggingFaceEmbeddings(model_name=model_name)
        else:
            raise ValueError(f"Unsupported embedding provider: {provider}")

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of texts.
        """
        return self.embeddings.embed_documents(texts)

    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query string.
        """
        return self.embeddings.embed_query(text)
