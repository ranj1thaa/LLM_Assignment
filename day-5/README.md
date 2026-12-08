# Day 5 - Advanced RAG

## Overview

This project improves the basic Retrieval-Augmented Generation (RAG) pipeline developed in Day 4.

The objective is to improve retrieval accuracy, reduce irrelevant context, and provide better context to the LLM.

## Problems with Basic RAG

Basic RAG can have the following problems:

1. Missed retrieval: The relevant chunk exists but is not retrieved.
2. Broken context: Important information is separated between chunks.
3. Noisy prompts: Irrelevant chunks distract the LLM.

## Advanced RAG Architecture

```text
                 DOCUMENTS
                     |
                     v
              Document Loading
                     |
                     v
          Structure-Aware Chunking
                     |
             +-------+-------+
             |               |
             v               v
        Parent Chunks    Child Chunks
                             |
                             v
                         Embeddings
                             |
                             v
                         ChromaDB
                             |
                             |
USER QUESTION               |
      |                      |
      v                      |
  Query Processing           |
      |                      |
      +----------+-----------+
                 |
          +------+------+
          |             |
          v             v
      Vector Search  BM25 Search
          |             |
          +------+------+
                 |
                 v
       Reciprocal Rank Fusion
                 |
                 v
          Candidate Chunks
                 |
                 v
        Cross-Encoder Reranking
                 |
                 v
        Top Relevant Child Chunks
                 |
                 v
          Parent Expansion
                 |
                 v
          Context Construction
                 |
                 v
             Groq LLM
                 |
                 v
          Answer with Citations
```

## Techniques Implemented

### 1. Recursive Chunking

Splits large documents into smaller pieces while attempting to preserve paragraphs and sentences.

### 2. Structure-Aware Chunking

Uses Markdown headings to identify parent sections.

### 3. Parent-Child Chunking

- Parent chunks preserve the larger section.
- Child chunks are smaller and used for retrieval.
- After retrieval, the corresponding parent section is supplied as context.

### 4. Hybrid Search

Combines two retrieval approaches:

- Vector search: finds semantically similar content.
- BM25: finds keyword matches.

### 5. Reciprocal Rank Fusion

Combines the rankings from vector and keyword search.

RRF formula:

RRF Score = 1 / (k + rank)

The rankings are combined to produce a candidate list.

### 6. Reranking

A cross-encoder model evaluates the relevance of each candidate against the user's question.

Model:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

The most relevant chunks are selected.

### 7. Parent Expansion

Instead of sending only a small child chunk to the LLM, the system retrieves its parent section to provide additional context.

## Technology Stack

- Python
- Sentence Transformers
- ChromaDB
- BM25
- Cross-Encoder
- Groq API
- OpenAI Python SDK

## Project Structure

```text
day-5/
|
|-- documents/
|   |-- rag_fundamentals.md
|   |-- rag_troubleshooting.md
|
|-- ingest.py
|-- chunking.py
|-- embed.py
|-- store.py
|-- retrieve.py
|-- rerank.py
|-- rag.py
|-- evaluate.py
|
|-- test_questions.md
|-- results.md
|-- requirements.txt
|-- README.md
|
|-- chroma_db/  (generated locally)
```

## Setup

Activate the existing virtual environment from the project root:

```bash
source day-1/venv/bin/activate
```

Install dependencies:

```bash
pip install -r day-5/requirements.txt
```

Make sure the project root `.env` file contains:

```text
GROQ_API_KEY=your_groq_api_key
```

## Running the Application

Run these commands from the `LLM_assignments` project root.

### Step 1: Load documents

```bash
python day-5/ingest.py
```

### Step 2: Test chunking

```bash
python day-5/chunking.py
```

### Step 3: Test embeddings

```bash
python day-5/embed.py
```

### Step 4: Store documents in ChromaDB

```bash
python day-5/store.py
```

### Step 5: Test hybrid retrieval and reranking

```bash
python day-5/retrieve.py
```

### Step 6: Run the RAG application

```bash
python day-5/rag.py
```

### Step 7: Evaluate baseline and advanced retrieval

```bash
python day-5/evaluate.py
```

## Evaluation

The same questions are used to compare:

| Baseline RAG        | Advanced RAG                        |
| ------------------- | ----------------------------------- |
| Fixed-size chunks   | Structure-aware parent-child chunks |
| Vector search       | Hybrid search                       |
| Top-3 retrieval     | Candidate retrieval + reranking     |
| Child chunk context | Parent section context              |

See `results.md` for actual evaluation observations.

## Conclusion

The advanced RAG pipeline combines semantic search, keyword search, ranking, and parent-context expansion to improve the relevance and quality of retrieved information.
