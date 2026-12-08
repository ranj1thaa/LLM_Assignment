
from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker = None


def load_reranker():
    global _reranker

    if _reranker is None:
        _reranker = CrossEncoder(MODEL_NAME)

    return _reranker


def rerank_documents(query, documents, top_n=3):
    if not documents:
        return []

    model = load_reranker()

    pairs = [
        (query, document["content"])
        for document in documents
    ]

    scores = model.predict(pairs)

    ranked = []

    for document, score in zip(documents, scores):
        item = document.copy()
        item["rerank_score"] = float(score)
        ranked.append(item)

    ranked.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked[:top_n]
