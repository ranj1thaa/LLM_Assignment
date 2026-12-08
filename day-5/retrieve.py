
import re
import chromadb

from pathlib import Path
from rank_bm25 import BM25Okapi

from ingest import load_documents
from chunking import create_parent_child_chunks
from embed import load_embedding_model
from rerank import rerank_documents


DB_PATH = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "day5_rag_documents"


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def get_data():
    documents = load_documents()
    parents, children = create_parent_child_chunks(documents)

    parent_map = {
        parent["parent_id"]: parent
        for parent in parents
    }

    return children, parent_map


def get_collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_collection(COLLECTION_NAME)


def baseline_vector_search(query, top_k=3):
    """Original-style vector-only retrieval."""
    children, _ = get_data()

    if not children:
        return []

    model = load_embedding_model()
    query_embedding = model.encode(query).tolist()

    collection = get_collection()

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    retrieved = []

    for i, child_id in enumerate(result["ids"][0]):
        child = next(
            (item for item in children if item["child_id"] == child_id),
            None
        )

        if child:
            item = child.copy()
            item["vector_distance"] = result["distances"][0][i]
            retrieved.append(item)

    return retrieved


def hybrid_search(query, candidate_k=10):
    children, _ = get_data()

    if not children:
        return []

    collection = get_collection()
    model = load_embedding_model()

    query_embedding = model.encode(query).tolist()

    vector_result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(candidate_k, collection.count())
    )

    vector_ids = vector_result["ids"][0]

    # Keyword retrieval using BM25.
    tokenized_corpus = [
        tokenize(child["content"])
        for child in children
    ]

    bm25 = BM25Okapi(tokenized_corpus)
    keyword_scores = bm25.get_scores(tokenize(query))

    keyword_ranked = sorted(
        zip(children, keyword_scores),
        key=lambda item: item[1],
        reverse=True
    )

    keyword_ids = [
        item[0]["child_id"]
        for item in keyword_ranked[:candidate_k]
    ]

    child_map = {
        child["child_id"]: child
        for child in children
    }

    # Reciprocal Rank Fusion.
    rrf_scores = {}

    for rank, child_id in enumerate(vector_ids, start=1):
        rrf_scores[child_id] = (
            rrf_scores.get(child_id, 0) + 1 / (60 + rank)
        )

    for rank, child_id in enumerate(keyword_ids, start=1):
        rrf_scores[child_id] = (
            rrf_scores.get(child_id, 0) + 1 / (60 + rank)
        )

    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    candidates = []

    for child_id in ranked_ids:
        if child_id in child_map:
            item = child_map[child_id].copy()
            item["rrf_score"] = rrf_scores[child_id]
            candidates.append(item)

    return candidates[:candidate_k]


def advanced_retrieve(query, candidate_k=15, top_n=5):
    children, parent_map = get_data()

    candidates = hybrid_search(query, candidate_k)

    reranked = rerank_documents(
        query,
        candidates,
        top_n=top_n
    )

    # Expand child chunks to their parent sections.
    expanded = []
    seen_parent_ids = set()

    for child in reranked:
        parent_id = child["parent_id"]

        if parent_id in seen_parent_ids:
            continue

        parent = parent_map.get(parent_id)

        if parent:
            expanded.append({
                "source": parent["source"],
                "parent_id": parent_id,
                "child_id": child["child_id"],
                "content": parent["content"],
                "rerank_score": child["rerank_score"]
            })

            seen_parent_ids.add(parent_id)

    return expanded


if __name__ == "__main__":
    question = input("Enter your question: ")

    print("\n--- Baseline Vector Search ---")

    for item in baseline_vector_search(question):
        print(item["source"], item["child_id"])
        print(item["content"][:200])

    print("\n--- Advanced Hybrid + Reranking + Parent Expansion ---")

    for item in advanced_retrieve(question):
        print(item["source"], item["parent_id"])
        print(item["content"][:300])
