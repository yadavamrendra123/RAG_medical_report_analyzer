import pytest
from worker.utils.pii_detector import PIIDetector
from worker.utils.chunker import Chunker

def test_pii_redaction():
    text = "Patient John Doe (DOB: 01/01/1980) lives at 123 Main St."
    redacted = PIIDetector.redact(text)
    
    assert "John Doe" not in redacted
    assert "01/01/1980" not in redacted
    assert "[DATE]" in redacted
    # Note: Regex for name might be tricky, checking if it changed at least
    
def test_chunking():
    text = "Sentence one. " * 50 # Long text
    chunker = Chunker(chunk_size=100, chunk_overlap=10)
    chunks = chunker.chunk_text(text)
    
    assert len(chunks) > 0
    assert "chunk_id" in chunks[0]
    assert len(chunks[0]["content"]) <= 100
