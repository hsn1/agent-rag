import argparse
# from core.rag_pipeline import pipeline_instance
from core.rag_pipeline import RAGPipeline

from utils.helpers import jaccard_similarity, semantic_relevance, combined_relevance
pipeline_instance = RAGPipeline()
def evaluate_query(query: str, alpha: float = 0.3, top_n: int = 5):
    """Retrieve docs with pipeline and score each one."""
    docs = pipeline_instance.retriever.get_relevant_documents(query)

    if not docs:
        print(f"\n No documents retrieved for query: {query}")
        return

    print(f"\n Query: {query}")
    print("=================================================")

    scored_docs = []
    for i, doc in enumerate(docs[:top_n], 1):
        text = doc.page_content
        source = doc.metadata.get("source", "Unknown")

        lex = jaccard_similarity(query, text)
        sem = semantic_relevance(query, text)
        combined = combined_relevance(query, text, alpha=alpha)

        scored_docs.append({
            "rank": i,
            "source": source,
            "lexical": lex,
            "semantic": sem,
            "combined": combined,
            "content": text[:200] + ("..." if len(text) > 200 else "")
        })

    # Sort by combined score
    scored_docs = sorted(scored_docs, key=lambda x: x["combined"], reverse=True)

    for doc in scored_docs:
        print(f"\n Doc #{doc['rank']} | Source: {doc['source']}")
        print(f"Lexical (Jaccard):   {doc['lexical']:.4f}")
        print(f"Semantic (CrossEnc): {doc['semantic']:.4f}")
        print(f"Combined Score:      {doc['combined']:.4f}")
        print(f"Content Preview:     {doc['content']}")
        print("-------------------------------------------------")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate RAG retrieval relevance.")
    parser.add_argument("--query", type=str, required=True, help="The query string")
    parser.add_argument("--alpha", type=float, default=0.3, help="Weight for lexical relevance (default=0.3)")
    parser.add_argument("--top_n", type=int, default=5, help="Number of top documents to evaluate")
    args = parser.parse_args()

    evaluate_query(args.query, alpha=args.alpha, top_n=args.top_n)
