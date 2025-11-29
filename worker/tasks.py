from celery import Celery
import os
import logging
from worker.utils.text_extractor import TextExtractor
from worker.utils.pii_detector import PIIDetector
from worker.utils.chunker import Chunker
from worker.utils.embedder import Embedder

# Configure Celery
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery('worker', broker=redis_url, backend=redis_url)

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def process_document(self, file_path: str, patient_id: str = None):
    """
    Full pipeline: Extract -> Redact -> Chunk -> Embed -> Index
    """
    logger.info(f"Processing document: {file_path}")
    
    try:
        # 1. Text Extraction
        if file_path.endswith(".pdf"):
            pages = TextExtractor.extract_from_pdf(file_path)
            full_text = "\n".join([p["content"] for p in pages])
        else:
            # TODO: Support other formats
            full_text = TextExtractor.extract_from_text(file_path)
            
        # 2. PII Redaction
        if os.getenv("ENABLE_PII_REDACTION", "True") == "True":
            clean_text = PIIDetector.redact(full_text)
        else:
            clean_text = full_text
            
        # 3. Chunking
        chunker = Chunker()
        chunks = chunker.chunk_text(clean_text, metadata={"source": file_path, "patient_id": patient_id})
        
        # 4. Embedding
        embedder = Embedder(provider="openai") # Configurable
        texts = [c["content"] for c in chunks]
        vectors = embedder.embed_documents(texts)
        
        # 5. Indexing
        logger.info(f"Generated {len(vectors)} vectors for {file_path}")
        
        from shared.vector_store.factory import get_vector_store
        import asyncio
        
        # Prepare documents for vector store
        docs_to_index = []
        for i, chunk in enumerate(chunks):
            docs_to_index.append({
                "content": chunk["content"],
                "metadata": chunk["metadata"],
                "embedding": vectors[i]
            })
            
        # Add to vector store (async call in sync context needs handling, or use sync adapter)
        # For simplicity in this worker, we'll run the async method
        vector_store = get_vector_store()
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we are in an event loop (unlikely for standard celery, but possible)
            # We might need a different approach or a sync wrapper.
            # For now, assuming standard celery worker without running loop:
            loop.run_until_complete(vector_store.add_documents(docs_to_index))
        else:
            loop.run_until_complete(vector_store.add_documents(docs_to_index))

        return {"status": "success", "chunks_count": len(chunks)}
        
    except Exception as e:
        logger.error(f"Error processing document: {e}")
        self.retry(exc=e, countdown=60, max_retries=3)
