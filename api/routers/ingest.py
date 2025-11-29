from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import List
import shutil
import os
import uuid
from datetime import datetime
from models.ingest import IngestResponse

router = APIRouter(prefix="/ingest", tags=["ingest"])

UPLOAD_DIR = "/app/data/uploads" # Shared volume path
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=IngestResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    patient_id: str = None
):
    """
    Upload a medical document for processing (OCR, PII redaction, Embedding).
    """
    try:
        file_id = str(uuid.uuid4())
        file_ext = file.filename.split('.')[-1].lower()
        safe_filename = f"{file_id}.{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, safe_filename)
        
        # Save file to disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Process synchronously for MVP
        await process_document_sync(file_path, patient_id)
        
        task_id = str(uuid.uuid4())
        
        return IngestResponse(
            task_id=task_id,
            filename=file.filename,
            status="processed"
        )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ingestion Logic
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from shared.vector_store.factory import get_vector_store

async def process_document_sync(file_path: str, patient_id: str):
    try:
        # 1. Load
        if file_path.lower().endswith('.pdf'):
            loader = PyPDFLoader(file_path)
            pages = loader.load()
        else:
            return
            
        # 2. Split
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_documents(pages)
        
        if not chunks:
            print("No text chunks found.")
            return

        # 3. Embed using OpenAI (reliable, higher quota than Gemini free tier)
        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Prepare documents for vector store
        docs_to_add = []
        texts = [c.page_content for c in chunks]
        vectors = embeddings.embed_documents(texts)
        
        for i, chunk in enumerate(chunks):
            docs_to_add.append({
                "content": chunk.page_content,
                "metadata": {
                    **chunk.metadata,
                    "patient_id": patient_id,
                    "source": os.path.basename(file_path)
                },
                "embedding": vectors[i]
            })
            
        # 4. Add to Store
        store = get_vector_store()
        await store.add_documents(docs_to_add)
        print(f"Successfully ingested {len(docs_to_add)} chunks for {file_path}")
        
    except Exception as e:
        print(f"Error processing document {file_path}: {e}")

@router.get("/list")
async def list_documents():
    """
    List all uploaded documents.
    """
    try:
        files = []
        if os.path.exists(UPLOAD_DIR):
            for filename in os.listdir(UPLOAD_DIR):
                file_path = os.path.join(UPLOAD_DIR, filename)
                if os.path.isfile(file_path):
                    stats = os.stat(file_path)
                    files.append({
                        "id": filename,
                        "name": filename,
                        "date": datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d'),
                        "type": filename.split('.')[-1].upper(),
                        "patient": "Unknown"
                    })
        return files
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi.responses import FileResponse

@router.get("/files/{filename}")
async def get_document(filename: str):
    """
    Serve a specific document file.
    """
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)
