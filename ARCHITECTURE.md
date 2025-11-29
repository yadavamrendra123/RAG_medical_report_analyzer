# System Architecture

This document provides a detailed overview of the RAG-based Medical Report Viewer's architecture, components, and data flows.

## High-Level Diagram

```mermaid
graph TD
    User[Clinician] -->|HTTPS| Web[Web UI (React)]
    Web -->|REST / JSON| API[API Gateway (FastAPI)]
    
    subgraph "Security Layer"
        API --> Auth[Auth Middleware (OIDC)]
        API --> Audit[Audit Logger]
    end
    
    subgraph "Application Core"
        API --> Ingest[Ingest Service]
        API --> RAG[RAG Orchestrator]
        RAG --> Agent[Clinical Agent (LangChain)]
    end
    
    subgraph "Async Processing"
        Ingest -->|Task| Queue[Redis Queue]
        Queue --> Worker[Celery Worker]
        Worker --> OCR[Text Extraction]
        Worker --> PII[PII Redaction]
        Worker --> Embed[Embedding Model]
    end
    
    subgraph "Data Persistence"
        Worker -->|Vectors| VectorDB[(FAISS / Vector Store)]
        Worker -->|Metadata| DB[(Postgres DB)]
        Worker -->|Files| Storage[(Object Storage / Disk)]
        RAG -->|Query| VectorDB
    end
```

## Components

### 1. Web UI (Frontend)
- **Tech Stack**: React, Vite, Tailwind CSS.
- **Responsibility**: Provides the user interface for document management, viewing, and the RAG chat.
- **Key Features**:
  - **Document Viewer**: Renders PDFs and highlights relevant sections.
  - **RAG Panel**: Chat interface for querying the medical agent.
  - **Secure Client**: Handles auth tokens and communicates with the API.

### 2. API Gateway (Backend)
- **Tech Stack**: Python, FastAPI.
- **Responsibility**: The central entry point for all client requests.
- **Key Modules**:
  - **Auth Middleware**: Validates JWT tokens and enforces RBAC (Role-Based Access Control).
  - **Ingest Router**: Handles file uploads and dispatches processing tasks.
  - **RAG Router**: Exposes endpoints for the Clinical Agent.
  - **Audit Service**: Logs all security-critical actions (who accessed what and when).

### 3. Worker Service (Async Processing)
- **Tech Stack**: Python, Celery.
- **Responsibility**: Handles heavy computational tasks off the main thread.
- **Pipeline**:
  1.  **Extraction**: Converts PDF/Images to text using OCR (Tesseract/PDF2Image).
  2.  **Redaction**: Detects and masks PII (Names, Dates, SSNs) using Regex/ML.
  3.  **Chunking**: Splits text into overlapping segments (e.g., 500 tokens) to preserve context.
  4.  **Embedding**: Converts text chunks into vector embeddings using OpenAI or HuggingFace models.
  5.  **Indexing**: Stores vectors in the Vector DB and metadata in Postgres.

### 4. Data Storage
- **Vector Store (FAISS)**: Stores high-dimensional vectors for semantic similarity search. In production, this can be swapped for Pinecone or Milvus.
- **Postgres DB**: Stores structured metadata (Patient IDs, Document Types, Dates) and user data.
- **Redis**: Acts as the message broker for the Celery task queue.
- **Object Storage**: Stores the raw and processed document files (e.g., S3 or local disk).

## Data Flows

### Ingestion Pipeline
1.  **Upload**: User uploads a file via the Web UI.
2.  **Queue**: API saves the file temporarily and pushes a task to Redis.
3.  **Process**: Worker picks up the task, extracts text, and runs PII detection.
4.  **Index**: Cleaned text is chunked, embedded, and indexed.
5.  **Ready**: Status is updated in the DB, making the document searchable.

### RAG Retrieval Pipeline
1.  **Query**: User asks a question (e.g., "What is the diagnosis?").
2.  **Embed**: The question is converted into a vector.
3.  **Search**: The system retrieves the top-k most similar chunks from the Vector Store, filtering by Patient ID.
4.  **Generate**: The LLM (via the Clinical Agent) receives the chunks + system prompt.
5.  **Response**: The agent generates a structured answer with citations and a confidence score.

## Security Architecture

- **Authentication**: OIDC-based (OpenID Connect). Users must authenticate to get a JWT.
- **Authorization**: RBAC ensures only authorized roles (e.g., `clinician`) can view patient data.
- **Encryption**:
  - **In Transit**: TLS 1.2+ for all communications.
  - **At Rest**: AES-256 encryption for stored files and database volumes.
- **Audit Logging**: Immutable logs capture every access and query event for compliance (HIPAA/GDPR).
