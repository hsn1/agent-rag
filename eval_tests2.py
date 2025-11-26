import json
import argparse
from pathlib import Path

from core.rag_pipeline import RAGPipeline
from utils.helpers import extract_keywords
from sentence_transformers import SentenceTransformer, util


# -------------------------------
# Semantic similarity
# -------------------------------
embedder = SentenceTransformer("all-MiniLM-L6-v2")


def semantic_similarity(a: str, b: str) -> float:
    """Cosine similarity between two strings."""
    if not a or not b:
        return 0.0
    emb1 = embedder.encode(a, convert_to_tensor=True)
    emb2 = embedder.encode(b, convert_to_tensor=True)
    return float(util.cos_sim(emb1, emb2).item())


# -------------------------------
# Case evaluation
# -------------------------------
def evaluate_case(pipeline: RAGPipeline, case: dict):
    q = case["question"]
    expected_sources = set(case.get("expected_sources", []))
    expected_keywords = set([kw.lower() for kw in case.get("expected_keywords", [])])

    # Run query through the RAG pipeline
    result = pipeline.query(q)

    # Extract actual sources (filenames only)
    detected_sources = {src["source"].split("/")[-1] for src in result["sources"]}

    # ---- Source Score ----
    source_score = len(expected_sources & detected_sources) / max(1, len(expected_sources))

    # ---- Keyword relevance in retrieved docs ----
    detected_keywords = set()
    for src in result["sources"]:
        for chunk in src["content"]:
            detected_keywords |= extract_keywords(chunk)

    detected_keywords = {kw.lower() for kw in detected_keywords}

    matched_keywords = expected_keywords & detected_keywords
    missed_keywords = expected_keywords - detected_keywords
    extra_keywords = detected_keywords - expected_keywords

    keyword_score = len(matched_keywords) / max(1, len(expected_keywords))

    # Score relevance of extra keywords
    extra_relevance = {}
    for kw in extra_keywords:
        sims = [semantic_similarity(kw, exp) for exp in expected_keywords]
        extra_relevance[kw] = max(sims) if sims else 0.0
    avg_extra_score = sum(extra_relevance.values()) / max(1, len(extra_relevance))

    # ---- LLM Answer evaluation ----
    llm_answer = result["answer"].lower()
    answer_matches = [kw for kw in expected_keywords if kw in llm_answer]
    answer_missed = expected_keywords - set(answer_matches)

    # Semantic fallback (if word not literally present)
    semantic_hits = {}
    for kw in answer_missed:
        sims = [semantic_similarity(kw, token) for token in llm_answer.split()]
        semantic_hits[kw] = max(sims) if sims else 0.0

    answer_score = (
        len(answer_matches) / max(1, len(expected_keywords))
        + sum(semantic_hits.values()) / max(1, len(semantic_hits))
    ) / 2

    # ---- Final Score (sources + keywords + answer) ----
    final_score = (0.4 * source_score) + (0.3 * (keyword_score + avg_extra_score) / 2) + (0.3 * answer_score)

    return {
        "id": case["id"],
        "question": q,
        "expected_sources": list(expected_sources),
        "detected_sources": list(detected_sources),
        "source_score": source_score,
        "expected_keywords": list(expected_keywords),
        "detected_keywords": list(detected_keywords),
        "matched_keywords": list(matched_keywords),
        "missed_keywords": list(missed_keywords),
        "extra_keywords": list(extra_keywords),
        "extra_relevance": extra_relevance,
        "keyword_score": keyword_score,
        "llm_answer": result["answer"],
        "answer_matches": answer_matches,
        "semantic_answer_hits": semantic_hits,
        "answer_score": answer_score,
        "final_score": final_score,
    }


# -------------------------------
# Main runner
# -------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests", type=str, required=True, help="Path to tests.json")
    parser.add_argument("--out", type=str, required=True, help="Output results.json")
    args = parser.parse_args()

    with open(Path(args.tests), "r", encoding="utf-8") as f:
        test_cases = json.load(f)["test_cases"]

    pipeline = RAGPipeline()

    results = [evaluate_case(pipeline, case) for case in test_cases]

    with open(Path(args.out), "w", encoding="utf-8") as f:
        json.dump({"results": results}, f, indent=2, ensure_ascii=False)

    print(f" Evaluation complete. Results saved to {args.out}")


if __name__ == "__main__":
    main()
