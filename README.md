# Enterprise Knowledge RAG Platform

Production-oriented Retrieval-Augmented Generation (RAG) platform for indexing technical documentation, performing semantic search, and generating citation-grounded answers using local LLMs.

---

## Architecture

![Architecture](assets/architecture.png)

---

## Overview

Enterprise Knowledge RAG Platform enables users to:

- Ingest public technical documentation
- Extract clean article content
- Generate vector embeddings
- Store embeddings in PostgreSQL with pgvector
- Perform semantic retrieval
- Generate grounded answers using a local LLM
- Track document ingestion and chat history
- Run asynchronous ingestion jobs with Redis and RQ

The project demonstrates modern AI engineering practices including Retrieval-Augmented Generation, vector search, background processing, Docker deployment, and evaluation workflows.

---

## Quick Start

```bash
# Start Ollama
ollama pull nomic-embed-text
ollama pull llama3.2:3b

# Launch application
docker compose up --build
```

Frontend:

http://localhost:8501

API:

http://localhost:8000


## Why Local LLMs

This platform uses Ollama for both embeddings and inference rather than a hosted API such as OpenAI or Anthropic, for three deliberate reasons:

- **Data privacy** — documents and queries never leave the local environment, which matters for any deployment involving sensitive, proprietary, or regulated content (e.g. clinical or internal enterprise documentation).
- **Cost control** — no per-token API costs, which makes the system viable for high-volume ingestion and evaluation without unpredictable billing.
- **No external dependency** — the system remains fully functional offline or in air-gapped environments, and is not subject to third-party API changes, rate limits, or deprecations.

This trade-off comes with a cost: local models (e.g. `llama3.2:3b`) are smaller and generally less capable than frontier hosted models, which is reflected in the evaluation results below. The architecture is designed so the LLM backend is swappable — a hosted model could be substituted with minimal code changes if higher answer quality were prioritized over privacy and cost.

## Key Design Decisions

### Local LLM Deployment 

Ollama was selected to enable private, offline inference and embedding generation without external API dependencies.

### PostgreSQL + pgvector

pgvector was chosen instead of a dedicated vector database to keep the architecture simple while leveraging a mature relational database system for both metadata and vector storage.

### Redis + RQ

Document ingestion is executed asynchronously to prevent long-running ingestion jobs from blocking API requests and degrading user experience.

### Dockerized Deployment

The platform is packaged with Docker Compose to provide reproducible local deployment and simplify onboarding and testing.


## Features

### Document Ingestion

- URL-based document ingestion
- Content extraction with Trafilatura
- Automatic chunking
- Embedding generation via Ollama
- Background ingestion jobs with Redis and RQ

### Semantic Retrieval

- Vector similarity search
- pgvector integration
- Configurable Top-K retrieval
- Source confidence scoring

### Answer Generation

- Citation-grounded responses
- Context-aware prompting
- Multi-document retrieval
- Local LLM inference using Ollama

### Operations

- Health monitoring
- Document dashboard
- Chat history
- Docker deployment
- Evaluation pipeline

---

## Technology Stack

| Layer | Technology |
|---------|------------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | PostgreSQL |
| Vector Store | pgvector |
| Queue | Redis |
| Workers | RQ |
| Embeddings | Ollama |
| LLM | Ollama |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Deployment | Docker |

---

## System Architecture

```text
Streamlit Frontend
        |
FastAPI Backend
        |
RAG Pipeline
   ├── Web Ingestion
   ├── Text Chunking
   ├── Embedding Generation
   ├── Vector Search
   └── LLM Generation
        |
PostgreSQL + pgvector
        |
Redis / RQ Worker
        |
Ollama
```

---

## Screenshots

### Platform Overview

![Overview](assets/overview.png)

### Document Dashboard

![Documents](assets/documents.png)

### Retrieval-Augmented Generation

![RAG Question](assets/rag-question.png)

### Cross-Domain Retrieval

![Airflow Question](assets/airflow-question.png)

---

## Supported Knowledge Domains

Current indexed examples include:

- Kubernetes
- Docker
- FastAPI
- LangChain
- OpenAI Retrieval
- Scikit-Learn
- Apache Airflow

The platform can be extended to any public documentation source.

---

## Local Development

### Clone Repository

```bash
git clone https://github.com/Evgenange/enterprise-rag-platform.git
cd enterprise-rag-platform
```

### Create Environment

```bash
python -m venv venv
```

Activate environment:

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

Create:

```text
.env
```

based on:

```text
.env.example
```

---

## Ollama Setup

Install Ollama and download models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Verify:

```bash
ollama list
```

---

## Docker Deployment

Build and start services:

```bash
docker compose up --build
```

Services:

- PostgreSQL
- pgvector
- Redis
- FastAPI
- RQ Worker
- Streamlit

Application:

```text
http://localhost:8501
```

API:

```text
http://localhost:8000
```

Health Check:

```text
http://localhost:8000/health/ready
```

---

## Example Questions

### Infrastructure

```text
What is a Kubernetes Service?
How does Docker networking work?
What are Kubernetes Service types?
```

### Backend Engineering

```text
What are FastAPI path parameters?
How does FastAPI validate request data?
```

### AI Engineering

```text
What is retrieval augmented generation?
How does semantic search work?
What is retrieval in AI systems?
```

### Machine Learning

```text
What is supervised learning?
What is classification?
```

### Data Engineering

```text
What is Apache Airflow?
What is a DAG?
```

---

## Evaluation Results

Evaluation was performed using a custom RAG evaluation framework measuring retrieval quality, keyword coverage, source utilization, and response latency.

| Metric | Result |
|----------|----------|
| Average Keyword Score | 87.5% |
| Average Latency | 2.51 sec |
| Average Retrieved Sources | 3.0 |
| Questions Evaluated | 2 |

Evaluation measures:

- Retrieval quality
- Keyword coverage
- Response latency
- Source utilization

---

## Project Structure

```text
enterprise-rag-platform/
│
├── assets/
│   ├── architecture.png
│   ├── overview.png
│   ├── documents.png
│   ├── rag-question.png
│   └── airflow-question.png
│
├── backend/
├── frontend/
├── evaluation/
├── scripts/
├── docs/
│
├── docker-compose.yml
├── requirements.txt
├── README.md
├── .env.example
└── .env.docker.example
```

---

## Future Improvements

- Hybrid Search (BM25 + Vector Search)
- Cross-Encoder Reranking
- Agentic Query Routing
- Authentication and User Management
- CI/CD Pipeline
- Monitoring and Metrics
- Kubernetes Deployment
- Cloud Storage Integration

---

## License

Copyright (c) 2026 Evgenia Angelidi

This repository is made available for educational, portfolio, and evaluation purposes only.

You may view the source code and learn from it.

You may not copy, redistribute, modify, sublicense, reproduce, or use substantial portions of this project in commercial or production environments without prior written permission from the author.

All rights remain reserved by the author.

---

## Author

**Evgenia Angelidi**

AI Research Engineer | Data Scientist | Machine Learning Engineer

LinkedIn: https://www.linkedin.com/in/evgenia-angelidi/

GitHub: https://github.com/Evgenange