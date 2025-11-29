from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Medical Report Viewer API",
    description="Backend API for RAG-based Medical Report Viewer",
    version="0.1.0"
)

# CORS Configuration
origins = [
    "http://localhost:5173",  # Vite default
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import ingest, rag

app.include_router(ingest.router)
app.include_router(rag.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "api"}

@app.get("/")
async def root():
    return {"message": "Medical Report Viewer API"}
