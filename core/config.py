import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATADIR: str = os.getenv("DATADIR", "/app/data")
    LANCEDB_PATH: str = os.getenv("LANCEDB_PATH", "/tmp/lancedb")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-base-en-v1.5")
    CROSS_ENCODER_MODEL: str = os.getenv("CROSS_ENCODER_MODEL", "BAAI/bge-reranker-base")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "google/flan-t5-base")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
    MAX_QUERY_LENGTH = int(os.getenv("MAX_QUERY_LENGTH", 1000))
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 1048576))# 1 MB
    ALLOWED_EXTENSIONS = os.getenv("ALLOWED_EXTENSIONS", {".txt", ".md", ".pdf"})
    WORKER = int(os.getenv("WORKER", 8))


settings = Settings()
