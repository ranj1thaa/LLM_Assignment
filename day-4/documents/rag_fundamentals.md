# RAG Fundamentals

## What is RAG?

RAG stands for Retrieval-Augmented Generation.
It allows an LLM to answer questions using external documents instead of relying only on its pretrained knowledge.
It is similar to an open-book examination where the model retrieves relevant information before answering.

## Why do we need RAG?

1. LLMs have a knowledge cutoff.
2. LLMs cannot automatically access private company documents.
3. LLMs can hallucinate information.

## Two phases of RAG

### 1. Indexing

- Load documents.
- Split documents into smaller chunks.
- Convert chunks into embeddings.
- Store embeddings in a vector database.

### 2. Querying

- Receive a user question.
- Convert the question into an embedding.
- Retrieve the most relevant chunks.
- Add retrieved context to the prompt.
- Generate an answer using the LLM.

## Embeddings

Embeddings convert text into numerical vectors.
Texts with similar meanings are represented by nearby vectors.
The same embedding model must be used for both documents and user questions.

## Vector databases

Examples:

- ChromaDB
- Pinecone
- Qdrant
- Weaviate

## RAG evaluation

Three important checks:

1. Retrieval: Did the correct chunk come back?
2. Faithfulness: Is the answer supported by the retrieved context?
3. Relevance: Does the answer address the question?
