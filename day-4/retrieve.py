
from sentence_transformers import SentenceTransformer
from store import collection

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_documents(question, top_k=3):
    question_embedding = model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_chunks = []

    for i in range(len(results["documents"][0])):
        retrieved_chunks.append({
            "content": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "chunk_id": results["metadatas"][0][i]["chunk_id"],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks


if __name__ == "__main__":
    question = input("Ask a question: ")

    results = retrieve_documents(question)

    for result in results:
        print("\nSource:", result["source"])
        print("Chunk:", result["chunk_id"])
        print("Distance:", result["distance"])
        print("Content:", result["content"])
