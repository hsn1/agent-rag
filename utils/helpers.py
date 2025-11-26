import re
from transformers import AutoTokenizer
from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from core.config import settings
# import spacy

# Load once
cross_encoder = CrossEncoder(settings.CROSS_ENCODER_MODEL, device="cpu")
tokenizer = AutoTokenizer.from_pretrained(settings.CROSS_ENCODER_MODEL, use_fast=True)

def truncate(text: str, max_tokens: int = 512) -> str:
    tokens = tokenizer.encode(text, truncation=True, max_length=max_tokens)
    return tokenizer.decode(tokens, skip_special_tokens=True)

def rerank(query: str, docs: list[Document], top_n: int = 3) -> list[Document]:
    pairs = [[truncate(query), truncate(doc.page_content)] for doc in docs]
    scores = cross_encoder.predict(pairs)
    reranked = sorted(zip(docs, scores), key=lambda x: x[1], reverse=True)
    return [doc for doc, _ in reranked[:top_n]]

def jaccard_similarity(query: str, text: str) -> float:
    q_tokens = set(re.findall(r"\w+", query.lower()))
    s_tokens = set(re.findall(r"\w+", text.lower()))
    if not q_tokens or not s_tokens:
        return 0.0
    return len(q_tokens & s_tokens) / len(q_tokens | s_tokens)

def semantic_relevance(query: str, text: str) -> float:
    return float(cross_encoder.predict([(query, text)])[0])

def combined_relevance(query: str, text: str, alpha: float = 0.3) -> float:
    lex_score = jaccard_similarity(query, text)
    sem_score = semantic_relevance(query, text)
    return alpha * lex_score + (1 - alpha) * sem_score

# nlp = spacy.load("en_core_web_sm")  # or fr_core_news_sm for French

# def extract_keywords(text: str):
#     doc = nlp(text.lower())
#     return {token.lemma_ for token in doc if token.pos_ in {"NOUN", "PROPN", "VERB"}}

# def keyword_overlap(query: str, doc_text: str):
#     q_keywords = extract_keywords(query)
#     d_keywords = extract_keywords(doc_text)
#     matched = q_keywords & d_keywords
#     missed = q_keywords - d_keywords
#     return {
#         "query_keywords": list(q_keywords),
#         "doc_keywords": list(d_keywords),
#         "matched": list(matched),
#         "missed": list(missed),
#         "score": len(matched) / max(1, len(q_keywords))
#     }