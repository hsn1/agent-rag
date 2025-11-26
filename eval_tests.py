import json
from pathlib import Path
from utils.helpers import jaccard_similarity, semantic_relevance, combined_relevance
from core.rag_pipeline import RAGPipeline
pipeline_instance = RAGPipeline()

# Load test cases from a JSON file
def load_test_cases(file_path: str):
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Test file not found: {file_path}")
    return json.loads(path.read_text(encoding="utf-8"))

def evaluate_case(case, alpha=0.3, top_n=3):
    """Run a single test case with relevance metrics."""
    query = case["question"]
    expected_sources = set(case.get("expected_sources", []))
    expected_keywords = set(case.get("expected_keywords", []))

    docs = pipeline_instance.retriever.get_relevant_documents(query)
    if not docs:
        return {
            "id": case["id"],
            "query": query,
            "error": "No documents retrieved"
        }

    results = []
    for doc in docs[:top_n]:
        text = doc.page_content
        source = doc.metadata.get("source", "Unknown")

        # Metrics
        lex = jaccard_similarity(query, text)
        sem = semantic_relevance(query, text)
        combined = combined_relevance(query, text, alpha=alpha)

        # Coverage checks
        source_match = source in expected_sources
        keyword_hits = [kw for kw in expected_keywords if kw.lower() in text.lower()]

        results.append({
            "source": source,
            "lexical_score": round(lex, 4),
            "semantic_score": round(sem, 4),
            "combined_score": round(combined, 4),
            "expected_source_match": source_match,
            "matched_keywords": keyword_hits,
            "content_preview": text[:200] + ("..." if len(text) > 200 else "")
        })

    return {
        "id": case["id"],
        "query": query,
        "results": results
    }

def run_tests(test_file: str, output_file: str = "eval_results.json", alpha=0.3):
    cases = load_test_cases(test_file)
    test_cases = cases.get("test_cases", [])

    report = {"test_results": []}
    for case in test_cases:
        res = evaluate_case(case, alpha=alpha)
        report["test_results"].append(res)

    Path(output_file).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Evaluation finished. Results saved to {output_file}")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Evaluate RAG pipeline with test cases JSON")
    parser.add_argument("--tests", type=str, required=True, help="Path to test cases JSON")
    parser.add_argument("--out", type=str, default="eval_results.json", help="Output JSON file")
    parser.add_argument("--alpha", type=float, default=0.3, help="Weight for lexical relevance")
    parser.add_argument("--top_n", type=int, default=3, help="Number of retrieved docs to evaluate")
    args = parser.parse_args()

    run_tests(args.tests, args.out, alpha=args.alpha)
