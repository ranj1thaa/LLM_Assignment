
from pathlib import Path

DOCUMENTS_DIR = Path(__file__).parent / "documents"


def load_documents():
    documents = []

    for file_path in DOCUMENTS_DIR.iterdir():
        if file_path.suffix.lower() in [".md", ".txt"]:
            content = file_path.read_text(encoding="utf-8")

            if content.strip():
                documents.append({
                    "source": file_path.name,
                    "content": content
                })

    return documents


if __name__ == "__main__":
    documents = load_documents()
    print("Total documents loaded:", len(documents))

    for document in documents:
        print(document["source"], "-", len(document["content"]), "characters")
