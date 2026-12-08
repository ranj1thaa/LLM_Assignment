# RAG Troubleshooting

## Common RAG failures and fixes

### 1. Wrong chunks retrieved

Possible fixes:

- Improve chunking.
- Increase top-k retrieval.
- Use hybrid search.

### 2. Important text gets cut between chunks

Possible fixes:

- Add chunk overlap.
- Use structure-aware chunking.

### 3. LLM ignores retrieved context

Possible fix:

- Use a stricter prompt instructing the model to answer only from the supplied context.

### 4. No relevant information found

The system should respond that it does not know instead of inventing an answer.

A similarity threshold can help filter irrelevant results, but it should be calibrated through testing.

### 5. Stale document index

When documents change, regenerate the embeddings and update the vector database.

## Chunking strategies

1. Fixed-size chunking with overlap.
2. Sentence or paragraph chunking.
3. Recursive chunking.
4. Structure-aware chunking.

A few hundred tokens per chunk and 10–20% overlap can be a starting point. The best settings depend on the documents and test questions.
