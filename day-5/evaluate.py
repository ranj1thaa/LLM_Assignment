
from retrieve import baseline_vector_search, advanced_retrieve


QUESTIONS = [
    "What are the two phases of RAG?",
    "What are the common RAG failure modes?",
    "What are the possible fixes for wrong chunks being retrieved?",
    "Why should the same embedding model be used for documents and queries?",
    "What is parent-child chunking?",
    "What is hybrid search?",
    "What is reranking?",
    "What are the levels in multi-level retrieval?",
    "Who invented Python?",
    "What is the capital of Japan?"
]


def evaluate():
    for index, question in enumerate(QUESTIONS, start=1):
        print("\n" + "=" * 70)
        print(f"Question {index}: {question}")

        print("\nBASELINE: Vector Search (Top 3)")

        baseline = baseline_vector_search(
            question,
            top_k=3
        )

        for item in baseline:
            print(
                f"- {item['source']} | {item['child_id']}"
            )
            print(item["content"][:180])

        print("\nADVANCED: Hybrid + Reranking + Parent Expansion")

        advanced = advanced_retrieve(
            question,
            candidate_k=10,
            top_n=3
        )

        for item in advanced:
            print(
                f"- {item['source']} | {item['parent_id']}"
            )
            print(item["content"][:250])


if __name__ == "__main__":
    evaluate()
