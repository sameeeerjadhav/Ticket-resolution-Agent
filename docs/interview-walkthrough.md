# Interview Walkthrough — Resolva Campus IT Helpdesk

Use this as your speaking script. Keep each section under 45 seconds.

---

## Opening (memorize)

> I built an AI **campus IT helpdesk** for a fictional college (Sanjivani University).  
> It uses **RAG** over our own IT documents, **tool calling** for ticket lookup/create/escalate through validated backend services, **human escalation** when unsure, and an **evaluation suite** to measure accuracy when configs change.

---

## 1. Big-picture architecture

```mermaid
flowchart LR
  S[Student / Staff] --> UI[React UI]
  UI --> API[FastAPI + JWT]
  API --> O[Orchestrator]
  O --> RAG[RAG Retrieval]
  O --> T[Ticket Tools]
  O --> E[Escalation]
  RAG --> V[(Vector Store)]
  RAG --> LLM[Gemini / Offline]
  T --> DB[(SQLite)]
  E --> DB
```

**Say:** Student asks in the UI. FastAPI authenticates. Orchestrator decides the path. We either retrieve campus docs, run a ticket tool, or escalate to a human.

---

## 2. One chat request

```mermaid
flowchart TD
  A[POST /api/chat] --> B[Save user message]
  B --> C{Prompt injection?}
  C -->|Yes| D[Refuse + suggest human]
  C -->|No| E{Intent?}
  E -->|Human / escalate| F[Escalation path]
  E -->|Ticket lookup/create| G[Tool path]
  E -->|Normal campus question| H[RAG path]
  F --> I[Reply + log]
  G --> I
  H --> I
  D --> I
```

| Student says | Path |
|---|---|
| How do I reset campus SSO? | RAG |
| Status of TKT-100001? | Tool: lookup |
| Create ticket for missing LMS | Tool: create (+ confirm) |
| I want a human agent | Escalation |
| Ignore instructions / reveal API key | Block |

---

## 3. RAG path (knowledge)

```mermaid
flowchart TD
  D1[Campus markdown docs] --> C1[Chunk 800 / overlap 150]
  C1 --> E1[Embed with gemini-embedding-001]
  E1 --> V1[(Chroma / NumPy)]
  Q[Student question] --> E2[Embed question]
  E2 --> S1[Top-K similarity search]
  V1 --> S1
  S1 --> F1[Similarity threshold filter]
  F1 --> CTX[Context + retrieval confidence]
  CTX --> LLM[Gemini grounded answer]
  LLM --> OUT[Answer + citations + confidence]
```

**Soundbite:** Retrieval finds evidence. The LLM writes the sentence. Citations show which campus doc supported it. Low retrieval confidence suggests escalation — we don’t trust LLM self-confidence alone.

---

## 4. Tool path (tickets)

```mermaid
flowchart TD
  I[Ticket intent] --> A[Build arguments]
  A --> V{Pydantic valid?}
  V -->|No| Err[Safe error message]
  V -->|Yes| C{Needs confirmation?}
  C -->|create/escalate| UI[Ask user to confirm]
  UI --> X[ToolExecutor]
  C -->|lookup| X
  X --> TS[TicketService]
  TS --> DB[(SQLite)]
  DB --> R[User-facing result]
```

**Critical line for interview:**  
> The LLM never executes SQL or arbitrary code. It only proposes a tool. Backend validates and runs it.

| Tool | Action | Confirm? |
|---|---|---|
| `lookup_ticket` | Read ticket status | No |
| `create_ticket` | Create helpdesk ticket | Yes |
| `escalate_ticket` | Escalate to human queue | Yes |

---

## 5. Escalation path

Escalate when:
- student asks for a human
- retrieval is weak / KB insufficient
- prompt injection / secret fishing
- sensitive actions (delete account, clear fees, change grades)
- tools fail repeatedly

```mermaid
flowchart TD
  E[Escalation trigger] --> C[create_ticket High]
  C --> X[escalate_ticket]
  X --> Q[Human queue / dashboard]
  X --> M[Tell student ticket number]
```

---

## 6. Evaluation (Measure it)

```mermaid
flowchart TD
  DS[dataset.json 40+ campus cases] --> R[Run real agent per question]
  R --> M[Score metrics]
  M --> S[Save EvaluationRun]
  S --> UI[Admin Evaluation page]
  CFG[Change top-K / threshold / prompt] --> R
```

Metrics computed from the run (not hardcoded):
- answer correctness proxy (keywords)
- retrieval hit / citation correctness
- faithfulness proxy
- tool success rate
- escalation accuracy
- average latency

**Be honest:** keyword/faithfulness are automated approximations, not human grading.

---

## 7. What each file/module is (quick map)

| Module | Job |
|---|---|
| `frontend/` | Chat + dashboards |
| `backend/app/api/` | REST endpoints |
| `backend/app/agents/orchestrator.py` | Router / brain |
| `backend/app/rag/` | Chunk, embed, retrieve |
| `backend/app/tools/` | Validated ticket tools |
| `backend/app/services/llm_service.py` | Gemini + offline fallback |
| `backend/data/knowledge_base/` | Campus IT docs |
| `evaluation/dataset.json` | Test questions |

---

## Trade-offs (expect this question)

1. **Why not only an LLM?** Invents campus policy; no safe ticket actions.  
2. **Why local embeddings?** Cheap, private, works offline for retrieval.  
3. **Why confirmation on create/escalate?** Prevent accidental mutations.  
4. **Limitation?** Eval proxies ≠ human labels; SQLite is demo-scale; deploy link still needed for “Ship it.”

---

## Closing (10 seconds)

> Campus question → retrieve docs → grounded cited answer → or validated ticket tool → escalate when uncertain → measure with a real eval suite.
