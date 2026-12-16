# Roadmap: Research Knowledge Assistant

From naive RAG to a measured, monitored LLM product with MCP and agents.
Design: [`docs/design.md`](docs/design.md).

**How each phase works:** concept → design decision (ADR) → build (one PR) → measure (evals) → write it up.
**Rule:** every phase ends with numbers in the "Results" line and a 2–3 sentence interview story.

---

## Phase 0: Scoping and design
- [x] Design doc draft (`docs/design.md`)
- [x] Roadmap (this file)
- [ ] Review and edit the design doc (users, question types, KPIs)
- [ ] Write 10 starter questions (2–3 unanswerable, 2–3 needing exact numbers)
- [ ] List starting papers per collection (DOIs / PMC IDs)
- [ ] Choose a product name

**Done when:** someone reading the design doc understands what is being built, for whom, and how success is measured.
**Interview story:** _How did you scope the project and define success?_

---

## Phase 1: Foundations
- [ ] Rename repo and update README pitch
- [ ] Fix chunker newline bug
- [ ] Wire ingestion to Redis/RQ (remove in-process background tasks)
- [ ] Fix sync DB calls inside async routes
- [ ] Batch embedding requests
- [ ] Add `collections` table and scope documents/chunks/queries to it (ADR 0001)
- [ ] Load collections from `collections/*.yaml`
- [ ] HNSW index on embeddings
- [ ] Deduplicate by DOI / file hash
- [ ] Run migrations on startup; Compose healthchecks
- [ ] Real pytest suite (unit tests + DB tests against a test database)

**Done when:** tests pass; two collections coexist without leaking into each other.
**Interview story:** _What was wrong with the first version, and how did you find it?_

---

## Phase 2: Paper ingestion
- [ ] Compare Docling vs GROBID on 10 papers (ADR 0002)
- [ ] PDF upload, DOI and PMC ID ingestion
- [ ] Metadata from Crossref / PubMed (title, authors, year, journal, licence)
- [ ] Sections, tables and page numbers stored
- [ ] Section-aware chunking with metadata on each chunk
- [ ] Ingestion status, readable errors, retries, idempotent jobs
- [ ] Ingest ≥ 50 papers across both collections

**Done when:** > 95% of PDFs parse with sections and metadata; failures are visible.
**Results:** _parse success %, avg chunks/paper, ingestion time/paper_
**Interview story:** _Why does document parsing decide RAG quality?_

---

## Phase 3: Eval dataset and harness
- [ ] 30–50 labelled questions per collection (all question types, ~20% unanswerable, ~20% numeric)
- [ ] Eval runner: `make eval COLLECTION=...`
- [ ] Retrieval metrics: recall@k, MRR
- [ ] Answer metrics: faithfulness, citation precision, numeric accuracy, abstention
- [ ] LLM judge calibrated against 30 human-labelled answers
- [ ] Reports saved with git SHA, model, prompt version, config
- [ ] **Baseline numbers recorded**; KPI targets confirmed in design doc

**Done when:** one command produces a report you trust.
**Results:** _baseline recall@5 / MRR / faithfulness / abstention / latency / cost_
**Interview story:** _How do you evaluate a RAG system?_

---

## Phase 4: Retrieval quality
- [ ] Full-text search (tsvector + GIN index)
- [ ] Hybrid search with reciprocal rank fusion (ADR 0003)
- [ ] Metadata filters (year, author, paper)
- [ ] Cross-encoder reranker (ADR 0004)
- [ ] Embedding model comparison
- [ ] Chunk size experiment

**Done when:** every change has a before/after row in the results table.
**Results:** _table: config → recall@5, MRR, latency_
**Interview story:** _What improved retrieval the most, and how do you know?_

---

## Phase 5: Generation, hallucination control and cost
- [ ] LLM provider interface (Ollama + one hosted provider) (ADR 0005)
- [ ] Versioned prompts in files
- [ ] Structured output: claims with chunk IDs
- [ ] Abstention threshold
- [ ] Citation verification step
- [ ] Deterministic numeric check
- [ ] Token, cost and latency logging per request
- [ ] Prompt caching (stable prefix)
- [ ] Model comparison and model-routing experiment

**Done when:** faithfulness and cost per question are measured for at least two models.
**Results:** _table: model/config → faithfulness, numeric accuracy, abstention, cost/question, p95 latency_
**Interview story:** _How did you reduce hallucinations and cost, and what were the trade-offs?_

---

## Phase 6: MCP server
- [ ] MCP server with the official Python SDK, reusing application services
- [ ] Tools: `list_collections`, `search_papers`, `get_paper_section`, `list_papers`, `ask_question`, `ingest_paper`
- [ ] API-key auth; write tools need write permission
- [ ] Tested with MCP Inspector and Claude Desktop
- [ ] Demo recording: Claude answering from your papers

**Done when:** an MCP client can find and cite papers through your server.
**Interview story:** _Why MCP, and how did you design tools for a model?_

---

## Phase 7: Research agent
- [ ] Plain tool-calling loop with harness: step/token/cost budgets, timeouts, tracing (ADR 0006)
- [ ] Use cases: comparison, discovery, study-characteristics extraction table
- [ ] Agent eval set (10–20 tasks per collection)
- [ ] Metrics: task success, tool-call accuracy, steps, cost per run
- [ ] Compare agent vs plain RAG on comparison questions

**Done when:** the agent beats plain RAG on multi-paper tasks, with numbers.
**Results:** _agent vs RAG: success rate, cost, latency_
**Interview story:** _When is an agent worth it over a workflow?_

---

## Phase 8: Production hardening
- [ ] Users, API keys, per-collection permissions
- [ ] Rate limiting
- [ ] Prompt-injection handling (retrieved text as data)
- [ ] Safe error responses with request IDs
- [ ] Retries with backoff for model calls
- [ ] Unit, integration and end-to-end tests
- [ ] Multi-stage, non-root Docker images; pinned dependencies; separate frontend/backend deps
- [ ] Security checklist documented

**Done when:** the security checklist passes.
**Interview story:** _What does "production-ready" mean for an LLM system?_

---

## Phase 9: Observability
- [ ] Langfuse tracing for every request and agent step (ADR 0007)
- [ ] Prometheus metrics; Grafana dashboard by KPI layer
- [ ] Structured JSON logs with request and trace IDs
- [ ] Feedback buttons in UI; negative feedback → eval dataset
- [ ] Alerts: error rate, latency, ingestion failures, abstention spike
- [ ] Daily online eval on sampled queries

**Done when:** any bad answer can be traced to its cause in under 5 minutes.
**Interview story:** _How do you monitor quality in production, not just uptime?_

---

## Phase 10: CI/CD and deployment
- [ ] GitHub Actions: ruff, mypy, pytest
- [ ] Eval gate: PR fails if recall@5 or faithfulness drops beyond tolerance
- [ ] Build and push images to GitHub Container Registry
- [ ] Deploy to VM with HTTPS (ADR 0008)
- [ ] Public demo (open-access collections) and private instance
- [ ] Auto-deploy on merge to `main`

**Done when:** a live URL exists and merging deploys it.
**Interview story:** _How do you ship LLM changes safely?_

---

## Phase 11: Portfolio packaging
- [ ] README: pitch, architecture, results across phases, KPIs
- [ ] ADRs complete
- [ ] 3-minute demo video
- [ ] Short write-up / blog post
- [ ] CV bullets with numbers
- [ ] Interview story bank (one per phase: problem → decision → result)

**Done when:** you can walk an interviewer through the system for 30 minutes.
