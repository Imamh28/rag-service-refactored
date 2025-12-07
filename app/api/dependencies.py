from app.services.embedding import EmbeddingService
from app.services.storage import get_storage_engine, DocumentStorage
from app.services.workflow import RagWorkflow
from app.core.config import settings

_embedder = EmbeddingService(vector_size=settings.VECTOR_SIZE)
_storage = get_storage_engine()
_workflow = RagWorkflow(storage=_storage, embedder=_embedder)

def get_rag_workflow() -> RagWorkflow:
    return _workflow

def get_storage() -> DocumentStorage:
    return _storage

def get_embedder() -> EmbeddingService:
    return _embedder