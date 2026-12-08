from sentence_transformers import SentenceTransformer

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(chunks):
    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(texts)

    return embeddings


if __name__ == "__main__":
    from ingest import load_documents, chunk_documents

    documents = load_documents()
    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)

    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(embeddings))
    print("Embedding dimensions:", len(embeddings[0]))
    print("\nFirst embedding preview:")
    print(embeddings[0][:10])