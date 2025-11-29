from fastapi import APIRouter, HTTPException, Depends
from models.rag import RAGRequest, RAGResponse
from core.agent import ClinicalAgent

router = APIRouter(prefix="/rag", tags=["rag"])
agent = ClinicalAgent()

from core.security import get_current_user, User
from core.audit import AuditLogger

@router.post("/query", response_model=RAGResponse)
async def query_documents(
    request: RAGRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Query the medical reports using RAG.
    """
    try:
        AuditLogger.log_action(
            user_id=current_user.id,
            action="RAG_QUERY",
            resource="rag",
            details={"query": request.query, "patient_id": request.patient_id}
        )
        
        response = await agent.process_query(
            query=request.query,
            patient_id=request.patient_id,
            filters=request.filters
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
