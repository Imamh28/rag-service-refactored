from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_TITLE: str = "Learning RAG Demo (Refactored)"
    QDRANT_URL: str = "http://localhost:6333"
    COLLECTION_NAME: str = "demo_collection"
    VECTOR_SIZE: int = 128
    
    class Config:
        env_file = ".env"

settings = Settings()