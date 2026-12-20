# Architecture

## Overview

The Support Ticket Resolution Agent is a modular AI customer-support platform:

1. React frontend for chat, tickets, knowledge, evaluation, and admin dashboards
2. FastAPI backend for auth, RAG, agent orchestration, and evaluation
3. SQLite for relational data
4. ChromaDB (with NumPy fallback) for vector retrieval
5. Google Gemini (`gemini-3.8-flash`, temperature 0) for grounded generation via `google-genai`
6. Gemini `gemini-embedding-001` embeddings, with Sentence Transformers (`all-MiniLM-L6-v2`) as the offline fallback

## Request flow

1. Authenticated user sends a chat message
2. Orchestrator classifies intent (knowledge / ticket tool / escalation / injection)
3. Knowledge intents run semantic retrieval then Gemini generation with citations
4. Tool intents validate arguments with Pydantic and execute backend services only
5. Sensitive tools require confirmation before mutation
6. Responses, retrieval context, and latency are logged for dashboards and evaluation

## Trust boundaries

- The LLM never executes SQL or arbitrary Python
- Database writes go through `TicketService` / validated tool handlers
- Uploaded documents are treated as untrusted content, not instructions
- Prompt-injection patterns are blocked before tool or RAG execution
