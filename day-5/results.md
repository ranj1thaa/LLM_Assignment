# Day 5 - Before and After RAG Evaluation

## Objective

Improve the Day 4 RAG pipeline using advanced chunking and retrieval techniques.

## Improvements implemented

1. Recursive chunking with overlap.
2. Structure-aware chunking using Markdown headings.
3. Parent-child chunk architecture.
4. Hybrid retrieval using vector search and BM25.
5. Reciprocal Rank Fusion (RRF).
6. Cross-encoder reranking.
7. Parent-context expansion.

## Before: Day 4 baseline

- Fixed-size chunks.
- Vector similarity search.
- Top-3 retrieval.
- Retrieved child chunks supplied as context.

## After: Day 5 advanced RAG

- Structure-aware parent-child chunks.
- Hybrid vector and keyword retrieval.
- Candidate ranking using RRF.
- Cross-encoder reranking.
- Parent sections supplied as context.

## Evaluation questions

Run:

```bash
python evaluate.py
```

Paste representative baseline and advanced retrieval outputs below.

### Example 1: Answerable question

Question:

Baseline results:

Advanced results:

Observation:

### Example 2: Answerable question

Question:

Baseline results:

Advanced results:

Observation:

### Example 3: Unanswerable question

Question:

Baseline answer:

Advanced answer:

Observation:

## Conclusion

The Day 5 pipeline improves retrieval by combining semantic and keyword search, reranking candidate chunks, and providing parent-level context to the LLM.

Actual evaluation observations should be added after testing.
