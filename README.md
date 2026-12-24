[![Architecture diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/sameeeerjadhav/ticket-resolution-agent?utm_source=readme&utm_medium=badge)

# Resolva — Campus IT Helpdesk Agent

AI-powered **campus IT helpdesk** for Sanjivani University (synthetic demo college). Built for Applied AI / AI Foundry recruitment demonstrations.

This is **not** a simple chatbot. It combines Retrieval-Augmented Generation (RAG), Gemini tool-calling orchestration, ticket lifecycle management, human escalation, evaluation metrics, and an admin dashboard.

> All content is **synthetic demonstration data** for a fictional campus. No real student information is used.

---

## Problem statement

Campus IT helpdesks are overloaded with repetitive student requests:

- SSO password resets and account lockouts
- Hostel / campus Wi-Fi failures
- LMS course access and fee-portal confusion
- Exam hall-ticket and lab-software issues

Students need fast, grounded answers from official IT docs. Staff need safe ticket lookup/creation and clear escalation when the AI is uncertain — without invented campus policy.

## Proposed solution

A modular FastAPI + React campus helpdesk agent that:

1. Retrieves answers from campus IT knowledge documents
2. Generates grounded responses with citations via Gemini
3. Uses validated tools for ticket lookup, creation, and escalation
4. Routes sensitive or low-confidence cases to human IT staff
5. Measures quality with a campus-specific evaluation suite

## Key features

**Implemented**

- JWT auth with customer / support agent / admin roles
- RAG pipeline (PDF/TXT/MD/DOCX), chunking, embeddings, ChromaDB (+ NumPy fallback)
- Gemini generation with offline-safe fallback when `GEMINI_API_KEY` is missing
- Tools: `lookup_ticket`, `create_ticket`, `escalate_ticket` with confirmation gates
- Human escalation workflow and ticket statuses
- Synthetic knowledge base (10 documents) and seeded demo users/tickets
- Evaluation dataset (40+ cases) with calculated metrics
- React dashboard: chat, tickets, knowledge, evaluation, admin stats
- Docker Compose deployment scaffolding
- Pytest coverage for auth, tickets, RAG chunking, retrieval, and agent tools

**Planned / future**

- True token streaming UI over SSE/WebSockets
- Human-in-the-loop annotation UI for faithfulness labels
- Multi-tenant organizations and SSO

## Technology stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy, SQLite |
| AI | Gemini `gemini-3.8-flash` (answers) + `gemini-embedding-001` (embeddings) via `google-genai`, ChromaDB (cosine), LangChain text splitter; local `all-MiniLM-L6-v2` as offline fallback |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Lucide, Recharts |
| Testing | Pytest, HTTPX |
| Deploy | Docker, Docker Compose |

## Interview walkthrough

Practice script + flowcharts: [docs/interview-walkthrough.md](docs/interview-walkthrough.md)

## System architecture

```mermaid
flowchart TD
  User[User] --> UI[React Frontend]
  UI --> API[FastAPI Backend]
  API --> Auth[JWT Auth RBAC]
  API --> Orch[Support Agent Orchestrator]
  Orch --> Intent[Intent Classification]
  Orch --> RAG[RAG Retrieval]
  RAG --> Docs[Document Processing]
  RAG --> Emb[Gemini Embeddings / MiniLM fallback]
  RAG --> Vec[ChromaDB / NumPy Store]
  Orch --> LLM[Gemini LLM Service]
  Orch --> Tools[Tool Execution]
  Tools --> Lookup[lookup_ticket]
  Tools --> Create[create_ticket]
  Tools --> Escalate[escalate_ticket]
  Orch --> Validate[Response Validation]
  Validate --> Answer[Final Answer + Citations]
  API --> DB[(SQLite)]
  API --> Eval[Evaluation Framework]
```

## RAG workflow

1. Upload or seed documents
2. Extract text, clean whitespace, chunk with LangChain `RecursiveCharacterTextSplitter` (1000 chars / overlap 150, word boundaries)
3. Embed with `gemini-embedding-001` (3072-dim, `RETRIEVAL_DOCUMENT` / `RETRIEVAL_QUERY` task types); without a working key, local `all-MiniLM-L6-v2` (384-dim)
4. Store chunks + metadata in vector DB (one collection per embedding model, so vectors never mix)
5. On query: embed → top-K cosine search → threshold filter
6. Build context for Gemini → answer + citations + retrieval confidence

Confidence is derived from retrieval scores (not LLM self-scoring alone).

## Agent tool-calling workflow

1. Classify intent
2. For tools, produce structured arguments
3. Validate with Pydantic schemas
4. Require confirmation for create/escalate
5. Execute through backend services only
6. Return tool results to the LLM for a user-facing summary
7. Enforce `MAX_TOOL_CALLS` to prevent loops

## Database schema

Core tables: `users`, `tickets`, `conversations`, `messages`, `escalations`, `knowledge_documents`, `ai_interaction_logs`, `evaluation_runs`, `evaluation_results`.

Tables are created on startup (`init_db`) and seeded with demo data.

## Screenshots

Add screenshots under `docs/screenshots/` after local runs:

- Chat with citations
- Admin dashboard charts
- Ticket management
- Knowledge indexing
- Evaluation results table

## Installation (local development)

### Prerequisites

- Python 3.11+
- Node.js 20+
- Gemini API key (optional for offline retrieval/tool demos; required for full LLM answers)

### Backend

```bash
cd backend
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # or cp .env.example .env
# set GEMINI_API_KEY in .env

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### Demo accounts

| Role | Email | Password |
|------|-------|----------|
| Customer | customer@demo.example | Customer123! |
| Agent | agent@demo.example | Agent123! |
| Admin | admin@demo.example | Admin123! |

## Environment variables

See `backend/.env.example` for the full list.

Important:

- `GEMINI_API_KEY` — never commit real keys
- `SECRET_KEY` — change for any shared deployment
- `CHUNK_SIZE`, `CHUNK_OVERLAP`, `RETRIEVAL_TOP_K`, `SIMILARITY_THRESHOLD`

## API documentation

- Swagger UI: http://localhost:8000/docs
- Written reference: [docs/api.md](docs/api.md)
- Architecture notes: [docs/architecture.md](docs/architecture.md)

## Evaluation methodology

Dataset: `evaluation/dataset.json` (40+ synthetic cases)

Categories covered:

- Direct KB questions
- Multi-document questions
- Ticket lookup / creation
- Escalation
- Insufficient knowledge
- Ambiguous prompts
- Prompt injection attempts

Metrics (computed from actual runs):

- Answer correctness (keyword-overlap proxy; **not** human-verified truth)
- Retrieval hit rate
- Citation correctness
- Faithfulness proxy (token overlap with retrieved context)
- Tool success rate
- Escalation accuracy
- Average latency

Run via UI (Admin → Evaluation) or CLI:

```bash
cd backend
.\.venv\Scripts\python ..\evaluation\run_evaluation.py --limit 20 --run-name local-smoke
```

### Actual evaluation results

No fabricated scores are published here. After you run the suite locally or in CI, paste the JSON summary into this section.

Example placeholder (replace with real output):

```text
(run evaluation to populate)
```

## Docker deployment

```bash
# configure backend/.env with GEMINI_API_KEY and SECRET_KEY first
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000

Persistent volume: `backend_data` for SQLite + vector store.

### Local vs production notes

- Local: uvicorn + Vite with proxy
- Production-style Compose: nginx frontend reverse-proxies `/api` to backend
- Keep secrets in env files / secret managers; never bake keys into images

## Testing

```bash
cd backend
.\.venv\Scripts\pytest -q
```

## Known limitations

- Faithfulness/correctness metrics are automated proxies, not human adjudication
- Gemini streaming is not yet exposed to the UI
- ChromaDB native wheels may fall back to the NumPy store on some Windows setups
- Single-node SQLite is for demo scale, not high-concurrency production

## Future improvements

- SSE/WebSocket streaming responses
- Hybrid BM25 + dense retrieval
- Human review queue for evaluation labels
- Observability (OpenTelemetry traces for RAG/tool spans)
- Postgres for production deployments
