# RAG-based Agentic Medical Report Viewer

A secure, production-grade Retrieval-Augmented Generation (RAG) system for viewing and querying medical reports. Designed for clinicians to easily ingest documents, view them, and ask clinical questions with cited evidence.

## Architecture

```mermaid
graph TD
    User[Clinician] --> Web[Web UI (React)]
    Web --> API[API Gateway (FastAPI)]
    API --> Auth[Auth Service (OIDC)]
    API --> RAG[RAG Orchestrator]
    API --> Ingest[Ingest Router]
    
    Ingest --> Queue[Redis Queue]
    Queue --> Worker[Worker Service]
    
    Worker --> OCR[Text Extraction / OCR]
    Worker --> PII[PII Redaction]
    Worker --> Embed[Embedding Model]
    Worker --> VectorDB[(Vector Store - FAISS)]
    
    RAG --> VectorDB
    RAG --> LLM[LLM (OpenAI/Local)]
    
    subgraph Storage
        VectorDB
        Postgres[(Metadata DB)]
        S3[(Document Store)]
    end
```

## Features

- **Secure Ingestion**: Upload PDF, Docx, TXT. Automatic text extraction and OCR.
- **Privacy First**: PII/PHI detection and redaction pipeline.
- **Clinical RAG Agent**: Ask questions, get structured answers with citations (File, Page, Excerpt).
- **Minimal UI**: Clean, distraction-free interface for document review.
- **Security**: RBAC, Audit Logging, and Encryption-ready.

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local web dev)
- Python 3.11+ (for local api dev)
- OpenAI API Key (for embeddings/LLM)

### Quick Start (Docker)

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd medical-report-viewer
   ```

2. **Configure Environment**
   Copy the example env file:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your `OPENAI_API_KEY`.

3. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```
   - Web UI: http://localhost:5173
   - API Docs: http://localhost:8000/docs

### Local Development

**API:**
```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload
```

**Worker:**
```bash
cd worker
pip install -r requirements.txt
celery -A tasks worker --loglevel=info
```

**Web:**
```bash
cd web
npm install
npm run dev
```

## Project Structure

- `/api`: FastAPI backend (Auth, RAG, Ingest).
- `/worker`: Celery worker for async processing (OCR, Embeddings).
- `/web`: React + Vite frontend.
- `/shared`: Shared Python modules (Vector Store adapters).
- `/infra`: Infrastructure configs (Docker, K8s).
- `/evaluation`: Scripts for evaluating RAG accuracy.

## Testing

Run unit tests:
```bash
pytest api/tests
pytest worker/tests
```
