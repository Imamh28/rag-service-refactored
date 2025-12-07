import time
from fastapi import APIRouter, Depends, HTTPException
from app.api.schemas import (
    QuestionRequest, QuestionResponse, 
    DocumentRequest, DocumentResponse, 
    StatusResponse
)
from app.services.workflow import RagWorkflow
from app.services.storage import DocumentStorage
from app.services.embedding import EmbeddingService
from app.api.dependencies import get_rag_workflow, get_storage, get_embedder

router = APIRouter()

@router.post("/ask", response_model=QuestionResponse)
def ask_question(
    req: QuestionRequest, 
    workflow: RagWorkflow = Depends(get_rag_workflow)
):
    start = time.time()
    try:
        result = workflow.invoke(req.question)
        return QuestionResponse(
            question=req.question,
            answer=result["answer"],
            context_used=result.get("context", []),
            latency_sec=round(time.time() - start, 3)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add", response_model=DocumentResponse)
def add_document(
    req: DocumentRequest,
    storage: DocumentStorage = Depends(get_storage),
    embedder: EmbeddingService = Depends(get_embedder)
):
    try:
        emb = embedder.embed(req.text)
        doc_id = storage.add(req.text, emb)
        return DocumentResponse(id=doc_id, status="added")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=StatusResponse)
def status(
    storage: DocumentStorage = Depends(get_storage),
    workflow: RagWorkflow = Depends(get_rag_workflow)
):
    return StatusResponse(
        storage_type=storage.get_type(),
        doc_count=storage.count(),
        graph_ready=workflow.runner is not None
    )