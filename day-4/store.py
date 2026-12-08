
import chromadb

from ingest import load_documents, chunk_documents
from embed import generate_embeddings

client = chromadb.PersistentClient(
    path="day-4/chroma_db"
)

collection = client.get_or_create_collection(
    name="rag_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_embeddings(chunks, embeddings):
    for chunk, embedding in zip(chunks, embeddings):
        collection.upsert(
            ids=[f"{chunk['source']}_{chunk['chunk_id']}"],
            embeddings=[embedding.tolist()],
            documents=[chunk["content"]],
            metadatas=[{
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"]
            }]
        )

    print(f"Stored {len(chunks)} chunks")


if __name__ == "__main__":
    documents = load_documents()
    chunks = chunk_documents(documents)
    embeddings = generate_embeddings(chunks)

    store_embeddings(chunks, embeddings)

    print("Total records:", collection.count())
