# API Reference

Base URL: `http://localhost:8000`

Interactive docs: `/docs`

## Authentication

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/auth/register` | Register customer |
| POST | `/api/auth/login` | OAuth2 form login |
| POST | `/api/auth/login/json` | JSON login for SPA |
| GET | `/api/auth/me` | Current user |

## Chat

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | Send message to support agent |
| GET | `/api/chat/history` | List sessions |
| GET | `/api/chat/{session_id}` | Session messages |

## Tickets

| Method | Path | Roles |
|--------|------|-------|
| GET | `/api/tickets` | Authenticated |
| GET | `/api/tickets/{id}` | Authenticated |
| POST | `/api/tickets` | Authenticated |
| PATCH | `/api/tickets/{id}` | Agent/Admin |
| POST | `/api/tickets/{id}/escalate` | Authenticated |

## Knowledge

| Method | Path | Roles |
|--------|------|-------|
| GET | `/api/knowledge` | Agent/Admin |
| POST | `/api/knowledge/upload` | Agent/Admin |
| DELETE | `/api/knowledge/{id}` | Agent/Admin |
| POST | `/api/knowledge/reindex` | Agent/Admin |

## Evaluation

| Method | Path | Roles |
|--------|------|-------|
| POST | `/api/evaluation/run` | Admin |
| GET | `/api/evaluation/results` | Admin |
| GET | `/api/evaluation/results/{id}` | Admin |
| GET | `/api/evaluation/compare` | Admin |

## Dashboard

| Method | Path | Roles |
|--------|------|-------|
| GET | `/api/dashboard/stats` | Agent/Admin |
| GET | `/api/dashboard/activity` | Agent/Admin |
