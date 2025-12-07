from abc import ABC, abstractmethod
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from app.core.config import settings

class DocumentStorage(ABC):
    @abstractmethod
    def add(self, text: str, vector: List[float]) -> int:
        pass

    @abstractmethod
    def search(self, vector: List[float], limit: int = 2) -> List[str]:
        pass

    @abstractmethod
    def count(self) -> int:
        pass

    @abstractmethod
    def get_type(self) -> str:
        pass

class InMemoryStorage(DocumentStorage):
    def __init__(self):
        self.docs = []

    def add(self, text: str, vector: List[float]) -> int:
        doc_id = len(self.docs)
        self.docs.append(text)
        return doc_id

    def search(self, vector: List[float], limit: int = 2) -> List[str]:
        if not self.docs:
            return []
        return [self.docs[0]] if self.docs else []
        
    def count(self) -> int:
        return len(self.docs)

    def get_type(self) -> str:
        return "InMemory"

class QdrantStorage(DocumentStorage):
    def __init__(self, url: str, collection_name: str, vector_size: int):
        self.client = QdrantClient(url)
        self.collection_name = collection_name
        self._ensure_collection(vector_size)
        self._doc_counter = 0 

    def _ensure_collection(self, size: int):
        self.client.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=size, distance=Distance.COSINE)
        )

    def add(self, text: str, vector: List[float]) -> int:
        doc_id = self._doc_counter
        self.client.upsert(
            collection_name=self.collection_name,
            points=[PointStruct(id=doc_id, vector=vector, payload={"text": text})]
        )
        self._doc_counter += 1
        return doc_id

    def search(self, vector: List[float], limit: int = 2) -> List[str]:
        hits = self.client.search(
            collection_name=self.collection_name, 
            query_vector=vector, 
            limit=limit
        )
        return [hit.payload["text"] for hit in hits]

    def count(self) -> int:
        return self._doc_counter

    def get_type(self) -> str:
        return "Qdrant"

def get_storage_engine() -> DocumentStorage:
    try:
        storage = QdrantStorage(
            settings.QDRANT_URL, 
            settings.COLLECTION_NAME, 
            settings.VECTOR_SIZE
        )
        print("Connected to Qdrant.")
        return storage
    except Exception as e:
        print(f"Qdrant not available ({e}). Falling back to in-memory list.")
        return InMemoryStorage()