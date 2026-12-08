
import chromadb
from pathlib import Path

from ingest import load_documents
from chunking import create_parent_child_chunks
from embed import load_embedding_model, create_embeddings


DB_PATH = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "day5_rag_documents"


def store_documents():
    documents = load_documents()
    parents, children = create_parent_child_chunks(documents)

    if not children:
        raise ValueError("No child chunks found.")

    model = load_embedding_model()

    texts = [child["content"] for child in children]
    embeddings = create_embeddings(texts, model)

    client = chromadb.PersistentClient(path=str(DB_PATH))

    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    collection.add(
        ids=[child["child_id"] for child in children],
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "source": child["source"],
                "parent_id": child["parent_id"]
            }
            for child in children
        ]
    )

    print("Documents stored successfully.")
    print("Parent sections:", len(parents))
    print("Child chunks stored:", len(children))


if __name__ == "__main__":
    store_documents()
