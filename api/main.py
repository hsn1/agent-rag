from fastapi import FastAPI
from api.endpoints import router
app = FastAPI(title="RAG API with LanceDB + BM25")

app.include_router(router, prefix="/rag", tags=["RAG"])
