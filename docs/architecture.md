# Architecture

## Overview

Enterprise Knowledge RAG Platform is a production-style Retrieval-Augmented Generation (RAG) system.

It allows users to ingest public documentation, generate embeddings, perform semantic search, and ask citation-grounded questions through a Streamlit frontend.

## Main Components

```text
Streamlit Frontend
        |
FastAPI Backend
        |
Services Layer
        |
PostgreSQL
        |
Ollama
```

## Ingestion Flow

```text
User submits URL
        |
FastAPI /documents/ingest-async
        |
Document created with pending status
        |
Background ingestion task starts
        |
Web page downloaded
        |
Main text extracted with Trafilatura
        |
Text split into chunks
        |
Embeddings generated with Ollama
        |
Chunks and embeddings stored in PostgreSQL
        |
Document status updated to indexed
```

## RAG Query Flow

```text
User asks question
        |
Question embedded with Ollama
        |
Semantic search finds relevant chunks
        |
Top chunks are inserted into prompt
        |
Ollama LLM generates grounded answer
        |
Answer and sources are returned
        |
Chat history is stored
```

## Backend Layers

```text
api/        HTTP endpoints
schemas/    Pydantic request/response models
models/     SQLAlchemy database models
services/   Business logic
db/         Database connection
core/       Config, logging, health
workers/    Background processing
```

## Current Retrieval Architecture

```text
Question
    |
Embedding Model
    |
Load Chunks From PostgreSQL
    |
Cosine Similarity (Python)
    |
Top K Chunks
    |
LLM Prompt
    |
Answer
```

## Planned Production Architecture

```text
Question
    |
Embedding Model
    |
pgvector Index
    |
Vector Similarity Search
    |
Top K Chunks
    |
LLM Prompt
    |
Answer
```

## Database Tables

```text
documents
|- id
|- title
|- source_url
|- source_type
|- status
|- created_at

document_chunks
|- id
|- document_id
|- chunk_index
|- content
|- embedding
|- token_count
|- metadata

chat_messages
|- id
|- question
|- answer
|- sources
|- created_at
```

## Production Features

* FastAPI REST API
* PostgreSQL persistence
* Alembic migrations
* Ollama embeddings
* Ollama generation
* Semantic search
* Citation-grounded answers
* Document dashboard
* Chat history
* Evaluation framework
* Structured logging
* Health and readiness checks
* Async ingestion

## Future Improvements

* pgvector similarity search
* Redis/RQ worker queue
* Dockerized deployment
* Cross-encoder reranking
* Authentication and user management
* CI/CD pipelines
* Multi-document collections
* Multi-user workspaces

```
```
