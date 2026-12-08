
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"


def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def create_embeddings(texts, model=None):
    if model is None:
        model = load_embedding_model()

    return model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )


if __name__ == "__main__":
    from ingest import load_documents
    from chunking import create_parent_child_chunks

    documents = load_documents()
    _, children = create_parent_child_chunks(documents)

    model = load_embedding_model()
    embeddings = create_embeddings(
        [child["content"] for child in children],
        model
    )

    print("Total chunks:", len(children))
    print("Embedding shape:", embeddings.shape)
