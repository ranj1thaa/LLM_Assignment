from pathlib import Path

# Get documents directory
DOCUMENTS_DIR = Path(__file__).parent / "documents"


def load_documents():
    documents = []

    # Read all Markdown and text files
    for file_path in DOCUMENTS_DIR.iterdir():
        if file_path.suffix.lower() in [".md", ".txt"]:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()
                documents.append({
                    "source": file_path.name,
                    "content": content
                })
    return documents

def chunk_documents(documents, chunk_size=500, overlap=50):
    chunks = []

    for doc in documents:
        content = doc["content"]
        start = 0
        chunk_id = 0

        while start < len(content):
            end = start + chunk_size

            chunk_text = content[start:end]

            chunks.append({
                "chunk_id": chunk_id,
                "source": doc["source"],
                "content": chunk_text
            })

            chunk_id += 1
            start += chunk_size - overlap

    return chunks
  

if __name__ == "__main__":
    docs = load_documents()

    print(f"Total documents loaded: {len(docs)}")

    chunks = chunk_documents(docs)

    print(f"\nTotal chunks created: {len(chunks)}")

    for chunk in chunks:
        print("\nSource:", chunk["source"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Content:", chunk["content"][:100])