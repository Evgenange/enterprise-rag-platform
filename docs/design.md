# Design Doc: Research Knowledge Assistant

| | |
|---|---|
| **Author** | Evgenia Angelidi |
| **Status** | Draft v0.1 (Phase 0) |
| **Last updated** | 2026-12-16 |
| **Working name** | Research Knowledge Assistant (repo currently `enterprise-rag-platform`) |

> This document defines *what* we are building and *why*, before any further code is written.
> Every later phase links back to a section here. Decisions that change this design are
> recorded as ADRs in `docs/adr/`.

---

## 1. Summary

Researchers spend a large share of their time searching full papers for specific facts:
a sensor's sampling rate, a cohort's sample size, how a study defined a menstrual-cycle phase.
Abstracts rarely contain these details, so people re-read PDFs again and again.

The Research Knowledge Assistant lets researchers organise papers into **collections**
(for example *HRV and hormonal profiles in female athletes* and *Mobilise-D*) and ask
questions across them. Every answer is grounded in the papers and cited down to
**paper, section and page**. If the papers do not contain the answer, the system says so.

Users can reach it through:
- a **web UI** (Streamlit),
- a **REST API** (FastAPI),
- an **MCP server**, so Claude Desktop, Claude Code or any MCP client can query the papers directly.

For questions that span many papers (comparisons, discovery, extracting study characteristics
into a table), a **research agent** plans and runs several retrieval steps.

The system is **topic-agnostic**: adding a new research area means creating a collection,
adding papers and adding an eval file, with **no code changes**.

---

## 2. Problem and users

### 2.1 Problem
- Key details live deep inside full texts (Methods, tables, supplementary material).
- Search engines and reference managers index metadata and abstracts, not full-text facts.
- General chatbots answer from training data, which is unverifiable and often wrong on specifics
  (sample sizes, units, protocol details).

### 2.2 Users (personas)

| Persona | Needs | Typical question |
|---|---|---|
| **PhD researcher** | Fast fact lookup while writing; trustworthy citations | "What RMSSD values were reported in the luteal phase?" |
| **Research engineer** | Protocol and sensor details to reproduce pipelines | "Which IMU and sampling rate did Mobilise-D use?" |
| **Senior researcher / PI** | Overview and comparison across studies | "Compare sample sizes and populations across our HRV papers." |
| **AI client (via MCP)** | Structured tools to query papers on a user's behalf | `search_papers(collection="mobilise-d", query=...)` |

### 2.3 Goals
1. Answer factual questions about a paper collection faster than manual search, with verifiable citations.
2. Never present unsupported claims as fact; abstain when the evidence is missing.
3. Support multi-paper questions through an agent.
4. Expose the knowledge base to AI clients via MCP.
5. Be measurable: every quality, latency and cost claim is backed by evals and monitoring.
6. Add new topics without code changes.

### 2.4 Non-goals (for now)
- Medical or clinical decision support. This is a research-reading tool.
- Writing literature reviews end to end.
- Searching papers outside the user's collections (no live web or PubMed search in v1).
- Fine-tuning models.

---

## 3. Use cases and question types

The eval set (section 10) is built around these four types, plus agent tasks.

| Type | Description | Example | Handled by |
|---|---|---|---|
| **Lookup** | A single fact from one paper | "What sampling rate was used for the lower-back sensor?" | RAG |
| **Synthesis** | Combine evidence from several chunks or papers | "How does HRV change across the menstrual cycle according to our papers?" | RAG |
| **Comparison** | Same attribute across several papers | "Compare cohort sizes across the Mobilise-D validation papers." | Agent |
| **Discovery** | Find papers matching criteria | "Which papers used wearable rings?" | Agent / metadata filter |
| **Extraction** | Build a structured table across papers | "Table of population, n, sensors and outcomes for every paper." | Agent |
| **Unanswerable** | Not covered by the collection | "What did these papers find about cortisol in swimmers?" | Must abstain |

---

## 4. Requirements

### 4.1 Functional
- **F1 Collections**: create, list and delete collections; each has a name, description, visibility
  (`shared` or `private`) and an owner.
- **F2 Ingestion**: add a paper by PDF upload, DOI, or PubMed Central ID. Extract title, authors, year,
  DOI, journal, sections, tables and page numbers. Track status (`pending → processing → indexed | failed`)
  with an error message on failure.
- **F3 Deduplication**: the same paper (by DOI, else content hash) is stored once per collection.
- **F4 Question answering**: answer a question within one collection, with claim-level citations
  (paper, section, page) and an explicit "not found" response.
- **F5 Filters**: restrict search by year range, author or paper.
- **F6 Agent**: multi-step research for comparison, discovery and extraction tasks.
- **F7 MCP server**: expose collections and search as MCP tools and resources.
- **F8 Feedback**: users rate answers (up/down plus optional comment).
- **F9 History**: per-user query history.

### 4.2 Non-functional
| ID | Requirement | Target |
|---|---|---|
| N1 | Latency, simple question (p50 / p95) | < 3 s / < 8 s with the production model |
| N2 | Latency, agent task (p95) | < 60 s |
| N3 | Availability | Single VM; best-effort 99% |
| N4 | **Extensibility** | New topic = config + data only; zero code changes |
| N5 | **Privacy** | Private collections visible only to their owner; local-model option so text never leaves the server |
| N6 | **Licensing** | Paywalled PDFs only in private collections; never committed to git; never in the public demo |
| N7 | Reproducibility | One command to run evals; reports versioned with model, prompt and config |
| N8 | Cost visibility | Token usage and estimated cost logged for every request |

---

## 5. KPIs and success metrics

Four layers, from business value down to engineering. Targets marked *(TBC)* are confirmed after the
Phase 3 baseline; you cannot set honest targets before measuring the starting point.

### 5.1 Product and user KPIs
| KPI | Definition | Measurement | Target |
|---|---|---|---|
| **Time saved per question** *(north star)* | Manual search time minus assisted time | Timed task study with 3–5 users, 5 tasks each | ≥ 70% reduction *(TBC)* |
| Weekly active users | Distinct users with ≥ 1 query per week | Query logs | Most target users |
| Answer acceptance rate | Thumbs-up ÷ rated answers | Feedback table | > 80% |
| Citation click-through | Answers where a cited source was opened | UI events | Tracked, no target (healthy = users verify) |

### 5.2 Quality metrics (offline evals and sampled online evals)
| Metric | Definition | Target |
|---|---|---|
| Retrieval recall@5 | Share of questions where an expected chunk/section is in the top 5 | > 0.85 *(TBC)* |
| MRR | Mean reciprocal rank of the first relevant result | > 0.70 *(TBC)* |
| Faithfulness | Share of answer claims supported by retrieved text | > 0.90 |
| Citation precision | Share of citations that support their claim | > 0.90 |
| Numeric accuracy | Share of numbers in answers found verbatim in a cited chunk | > 0.98 |
| Correct abstention | Share of unanswerable questions correctly declined | > 0.90 |
| False abstention | Share of answerable questions wrongly declined | < 0.10 |
| Agent task success | Comparison/extraction tasks judged correct | > 0.75 *(TBC)* |

### 5.3 Operational metrics (SLOs)
| Metric | Target |
|---|---|
| Latency p50 / p95 (simple) | < 3 s / < 8 s |
| API error rate | < 1% |
| Ingestion success rate | > 95% of PDFs parsed with sections and metadata |

### 5.4 Cost metrics
| Metric | Definition |
|---|---|
| **Cost per answered question** | Estimated provider cost (or infra cost share for local models) |
| Input / output tokens per query | Logged per request |
| Cost and steps per agent run | Logged per run, with budget limits enforced |

---

## 6. Data, collections and licensing

### 6.1 Collections are the core abstraction
Everything is scoped to a collection: documents, chunks, eval sets, queries and permissions.
A collection is defined by a config file plus its data:

```yaml
# collections/mobilise-d.yaml
slug: mobilise-d
name: Mobilise-D
description: Digital mobility outcomes and real-world gait assessment
visibility: shared            # shared | private
owner: evgenia
retrieval:
  top_k: 5
  reranker: true
chunking:
  strategy: section_aware
  max_tokens: 400
eval_dataset: evaluation/datasets/mobilise-d.yaml
```

Adding a topic: add a YAML file, ingest papers, add an eval dataset. No code changes (requirement N4).

### 6.2 Initial collections
| Collection | Visibility | Source |
|---|---|---|
| `hrv-hormonal-female-athletes` | shared (open-access) + private (user's own PDFs) | PubMed Central OA, user uploads |
| `mobilise-d` | shared | Open-access consortium papers (PMC, journal OA) |

### 6.3 Licensing rules
- **Shared collections** contain only open-access papers (licence recorded per paper, e.g. CC BY).
- **Private collections** may contain PDFs the user downloaded personally; visible only to that user.
- PDFs are **never committed to git**. The repo contains only the list of DOIs/PMC IDs for shared
  collections, so anyone can rebuild them.
- The **public demo** runs on shared (open-access) collections only.

---

## 7. Architecture

### 7.1 Current state (v0, inherited)
Streamlit → FastAPI → naive RAG (single vector search → prompt → Ollama) → Postgres/pgvector.
Web-page ingestion via trafilatura. See `docs/architecture.md`.

Known issues from the Phase 0 audit (fixed in Phase 1):
1. Chunker collapses newlines before splitting, so paragraph separators never match.
2. Redis/RQ queue is defined but never used; "async" ingestion runs in the API process.
3. Sync DB sessions inside `async` endpoints block the event loop.
4. Embeddings generated one request per chunk.
5. No vector index (HNSW); every search is a full scan.
6. No deduplication; no auth; raw exception text returned to clients; open delete endpoints.
7. Migrations not run in Docker Compose; no healthchecks; images run as root.
8. Most "tests" are scripts that pytest does not collect.
9. Eval set has 2 questions scored by keyword match.

### 7.2 Target state

```text
            Streamlit UI            MCP clients (Claude Desktop, IDEs)
                 |                              |
            FastAPI REST  ------------------  MCP server
                 \                              /
                  \------ Application services -/
                         |            |
                 RAG pipeline    Research agent (tool loop + harness)
                         |            |
        Retrieval: hybrid search (BM25 + vector, RRF) → filters → reranker
        Generation: LLM provider (Ollama | hosted) → structured answer
                    → citation verification → numeric check
                         |
        Postgres + pgvector  |  Redis + RQ worker (ingestion)  |  File storage (PDFs)

   Cross-cutting: auth & permissions · tracing (Langfuse) · metrics (Prometheus/Grafana)
                  · eval harness (offline + CI gate) · structured logging
```

Key principle: **REST API, MCP server and agent are thin adapters over the same services.**
Retrieval and generation logic exist once.

### 7.3 Proposed data model

| Table | Key columns | Notes |
|---|---|---|
| `users` | id, email, api_key_hash, role | Phase 8 |
| `collections` | id, slug, name, description, visibility, owner_id, config (JSONB) | New, Phase 1 |
| `documents` | id, collection_id, title, authors, year, doi, journal, licence, source_type, file_hash, status, error | `(collection_id, doi)` unique |
| `document_sections` | id, document_id, title, order, page_start, page_end | From PDF parsing |
| `chunks` | id, document_id, section_id, chunk_index, content, page, token_count, embedding (vector), tsv (tsvector) | HNSW index on embedding, GIN on tsv |
| `queries` | id, user_id, collection_id, question, answer, citations (JSONB), model, prompt_version, input_tokens, output_tokens, cost, latency_ms, trace_id | Replaces `chat_messages` |
| `feedback` | id, query_id, rating, comment | Feeds the eval set |
| `eval_runs` | id, git_sha, config (JSONB), metrics (JSONB), created_at | Tracks quality over time |

---

## 8. Key flows

### 8.1 Ingestion
1. Client submits a PDF, DOI or PMC ID to a collection → `documents` row with status `pending`.
2. Job enqueued on RQ; API returns immediately with the document ID.
3. Worker: fetch PDF (if DOI/PMC) → parse with Docling/GROBID → metadata (Crossref/PubMed) →
   sections, tables, pages → section-aware chunks → batched embeddings → store → status `indexed`.
4. Failures set status `failed` with a readable error; the job is retryable and idempotent.

### 8.2 Question answering
1. Validate request, check collection permissions.
2. Hybrid retrieval (full-text + vector), merged with reciprocal rank fusion, filtered, top ~30.
3. Rerank → keep top 5.
4. If the best score is below threshold → abstain ("not found in this collection").
5. Generate a structured answer: list of claims, each with supporting chunk IDs.
6. Verify: each claim is checked against its chunks; every number must appear verbatim in a cited chunk.
   Unsupported claims are removed or flagged.
7. Return answer and citations (paper, section, page); log tokens, cost, latency and trace ID.

### 8.3 Agent task
Tool-calling loop over tools: `search_papers`, `get_paper_section`, `list_papers`, `filter_papers`.
Harness limits: max steps, max tokens, max cost, timeout. Every step traced.
Output: answer or table, with citations per cell/claim.

### 8.4 MCP
Tools: `list_collections`, `search_papers`, `get_paper_section`, `list_papers`, `ask_question`,
`ingest_paper` (requires write permission). Resources: paper metadata. Auth via API key.

---

## 9. Hallucination and cost strategy

### 9.1 Hallucination defences (in pipeline order)
1. **Retrieval quality first**: hybrid search + reranking, measured by recall@k.
2. **Abstention**: score threshold plus an explicit instruction that "not found" is a valid answer.
3. **Structured output**: claims linked to chunk IDs, not free text with loose `[1]` markers.
4. **Citation verification**: LLM judge or entailment check per claim.
5. **Numeric check**: deterministic, every number must appear in a cited chunk.
6. **Low temperature** for factual answers; model choice backed by eval comparison.

### 9.2 Cost levers
1. Fewer, better chunks (reranker → top 5 instead of top 20).
2. Prompt caching: stable system prompt and instructions at the start of every request.
3. Model routing: small model for lookups, stronger model for synthesis and agents.
4. Embedding cache (embed each chunk once); exact-match answer cache.
5. Output length limits.
6. Agent budgets, tool-output truncation, context compaction.

**Rule:** no cost optimisation is merged unless quality evals stay within tolerance.

---

## 10. Evaluation strategy

### 10.1 Dataset
One file per collection in `evaluation/datasets/`, 30–50 questions each:
- covering every question type in section 3,
- ~20% **unanswerable**,
- ~20% requiring **exact numbers**,
- each answerable question labelled with expected paper(s) and section(s), and a reference answer.

Sources: the author's own questions, colleagues' real questions, and later, production
queries with negative feedback.

### 10.2 Metrics and graders
| Layer | Metric | Grader |
|---|---|---|
| Retrieval | recall@k, MRR | Code (label match) |
| Answer | faithfulness, citation precision | LLM judge with rubric; calibrated on 30 human-labelled answers |
| Answer | numeric accuracy | Code |
| Answer | correct / false abstention | Code |
| Agent | task success | LLM judge + human spot checks |
| Agent | steps, tool errors, cost | Code (from traces) |
| All | latency, tokens, cost | Code |

### 10.3 When evals run
- **Locally** on demand: `make eval COLLECTION=mobilise-d`.
- **In CI** on every PR: a fast subset; the PR fails if recall@5 or faithfulness drops by more than
  the agreed tolerance.
- **Online**: a sample of production queries scored daily; negative feedback reviewed weekly
  and added to the dataset.

Every run stores git SHA, model, prompt version and config in `eval_runs`.

---

## 11. Security and privacy
- API-key auth (Phase 8); per-collection permissions (owner, shared read).
- Rate limiting per key.
- Ingestion by DOI/PMC ID only resolves via known APIs (no arbitrary URL fetch); uploads limited
  by size and type. This removes the SSRF risk of the current URL ingestion.
- **Retrieved text is data, not instructions**: the prompt separates it clearly, and the agent
  cannot gain permissions from content.
- No raw exceptions in responses; errors logged with request ID.
- Secrets via environment / secret store, never in git.

## 12. Observability
- **Tracing**: Langfuse (or OpenTelemetry) span per stage: retrieve, rerank, generate, verify, and per agent step.
- **Metrics**: Prometheus counters/histograms for latency per stage, errors, tokens, cost, abstentions,
  retrieval scores. Grafana dashboard organised by the four KPI layers.
- **Logs**: structured JSON with request ID and trace ID.
- **Alerts**: error rate, p95 latency, ingestion failures, abstention-rate spike (often signals a
  retrieval regression).

## 13. Deployment
- **Local**: Docker Compose (API, worker, UI, Postgres, Redis, Ollama, Langfuse, Prometheus, Grafana).
- **Public demo**: single VM (e.g. Hetzner/DigitalOcean), Caddy for HTTPS, shared open-access collections only.
- **Private instance**: same images, private collections, local model option.
- **CI/CD**: GitHub Actions → lint, tests, eval gate → build images → deploy on merge to `main`.
- LLM provider chosen per deployment via config (decision recorded as an ADR in Phase 5).

## 14. Risks and open questions
| Risk / question | Mitigation / next step |
|---|---|
| PDF parsing quality (two-column layouts, tables) | Compare Docling vs GROBID on 10 papers in Phase 2; record ADR |
| Small local model hallucinates more | Measure; offer hosted model via config |
| Eval labels are effort-heavy | Start with 30 per collection; grow from feedback |
| Licensing of private PDFs | Strict private visibility; never in git or demo |
| Hosting cost with a local LLM | Decide in Phase 10 based on measured needs |
| Product name | Open: rename repo in Phase 1 |

## 15. Decision log
ADRs live in `docs/adr/NNNN-title.md`. Planned:
- 0001 Collections as the core abstraction
- 0002 PDF parser choice
- 0003 Hybrid search with reciprocal rank fusion
- 0004 Reranker choice
- 0005 LLM provider and model routing
- 0006 Agent framework: plain tool loop vs library
- 0007 Tracing tool choice
- 0008 Deployment target
