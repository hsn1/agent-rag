from pydantic import BaseModel
from typing import List

class QueryRequest(BaseModel):
    query: str

class Source(BaseModel):
    source: str
    content: List[str]
    lexical_relevance:  float
    semantic_relevance: float
    overall_relevance: float

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
