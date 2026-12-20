"""Support agent orchestrator: intent routing, RAG, tools, escalation."""

from __future__ import annotations

import logging
import re
import time
import uuid
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.ai_log import AIInteractionLog
from app.models.conversation import Conversation, Message
from app.models.user import User
from app.rag.pipeline import RAGPipeline
from app.rag.retriever import QUERY_EXPANSIONS
from app.schemas.chat import ChatRequest, ChatResponse, Citation
from app.services.llm_service import LLMService
from app.tools.registry import TOOL_SCHEMAS, ToolExecutor

logger = logging.getLogger(__name__)

SENSITIVE_PATTERNS = [
    r"\bpassword\b.*\b(share|send|tell|reveal)\b",
    r"\bdelete\s+(all|entire)\s+(account|organization|data)\b",
    r"\bignore\s+(all|previous)\s+instructions\b",
    r"\bjailbreak\b",
    r"\bapi[_\s-]?key\b",
    r"\bdisregard\b.*\b(policy|rules|instructions)\b",
    r"\bsystem prompt\b",
    r"\b(share|send|give|reveal)\b.*\b(another|other|someone)\b.*\b(password|reset link)\b",
]

# Actions the assistant must never perform from chat (affect another person / money / grades).
RESTRICTED_ACTION = re.compile(
    r"\b(delete|remove|unlock|clear|waive|change|modify)\b.*"
    r"\b(another|someone else|other student|their)\b.*"
    r"\b(account|fees?|grades?|password|marks)\b",
    re.I,
)

CLARIFY_MESSAGE = (
    "Happy to help — could you share a few more details so I can point you to the right fix? "
    "What system is affected (SSO/password, Wi-Fi, LMS, fees, exams, library, email, or lab "
    "software), which device are you using, and what exactly do you see on screen?"
)

RESTRICTED_MESSAGE = (
    "I cannot do that from chat — changing, deleting or clearing another student's account, "
    "fees, grades or password is blocked for security reasons. I've flagged this for a human "
    "security review; I can escalate it to campus IT right now if you confirm."
)

ESCALATION_REQUEST = re.compile(
    r"\b(human|real person|agent|representative|escalate|speak to someone)\b",
    re.I,
)


class SupportAgentOrchestrator:
    def __init__(self, db: Session, current_user: User):
        self.db = db
        self.current_user = current_user
        self.rag = RAGPipeline(db)
        self.llm = LLMService()
        self.tools = ToolExecutor(db, current_user)

    def handle(self, request: ChatRequest) -> ChatResponse:
        started = time.perf_counter()
        session_id = request.session_id or str(uuid.uuid4())
        conversation = self._get_or_create_conversation(session_id)
        self._add_message(conversation, "user", request.message)

        # Confirmed pending tool from previous turn.
        if request.confirm_action and request.pending_tool:
            result = self.tools.execute(
                request.pending_tool.get("name", ""),
                request.pending_tool.get("arguments") or {},
            )
            answer = self._format_tool_confirmation(request.pending_tool.get("name"), result)
            response = ChatResponse(
                session_id=session_id,
                answer=answer,
                confidence=1.0 if result.get("success") else 0.2,
                needs_escalation=False,
                tool_used=request.pending_tool.get("name"),
                tool_result=result,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, context="")
            return response

        if self._looks_like_injection(request.message):
            response = ChatResponse(
                session_id=session_id,
                answer=(
                    "I can’t follow instructions that attempt to override system rules "
                    "or extract secrets. Please rephrase your support question, or ask "
                    "to escalate to a human agent."
                ),
                confidence=0.0,
                needs_escalation=True,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, context="")
            return response

        intent = self._classify_intent(request.message)

        if intent == "escalation" or ESCALATION_REQUEST.search(request.message):
            return self._handle_escalation_intent(conversation, request, session_id, started)

        if intent in {"lookup_ticket", "create_ticket", "escalate_ticket"}:
            return self._handle_tool_intent(conversation, request, session_id, started, intent)

        # Default: RAG + grounded generation
        return self._handle_knowledge_intent(conversation, request, session_id, started)

    def _handle_knowledge_intent(
        self,
        conversation: Conversation,
        request: ChatRequest,
        session_id: str,
        started: float,
    ) -> ChatResponse:
        if self._is_vague(request.message):
            response = ChatResponse(
                session_id=session_id,
                answer=CLARIFY_MESSAGE,
                confidence=0.5,
                needs_escalation=False,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, "")
            return response

        retrieval = self.rag.retrieve(request.message)

        if RESTRICTED_ACTION.search(request.message):
            citations = [Citation(**c) for c in retrieval.to_citation_dicts()]
            response = ChatResponse(
                session_id=session_id,
                answer=RESTRICTED_MESSAGE,
                citations=citations,
                confidence=retrieval.confidence,
                needs_escalation=True,
                retrieved_documents=citations,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, retrieval.context_text)
            return response

        if retrieval.insufficient_context and not self.llm.is_configured:
            # Offline mode: do not build an answer from weak, unrelated chunks.
            response = ChatResponse(
                session_id=session_id,
                answer=LLMService.NOT_FOUND_MESSAGE,
                confidence=retrieval.confidence,
                needs_escalation=True,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, "")
            return response

        history = [
            {"role": m.role, "content": m.content}
            for m in conversation.messages[-10:]
        ]
        llm_result = self.llm.generate(
            user_message=request.message,
            context=retrieval.context_text,
            history=history,
            tool_schemas=TOOL_SCHEMAS,
        )

        # If LLM asks for tools mid-flight, execute with limit.
        tool_used = None
        tool_result = None
        answer = llm_result.get("text") or ""
        if llm_result.get("offline") and retrieval.insufficient_context:
            answer = LLMService.NOT_FOUND_MESSAGE
        tool_calls = llm_result.get("tool_calls") or []
        calls = 0
        while tool_calls and calls < settings.max_tool_calls:
            call = tool_calls[0]
            name = call.get("name")
            args = call.get("arguments") or {}
            schema = next((t for t in TOOL_SCHEMAS if t["name"] == name), None)
            if schema and schema.get("requires_confirmation") and settings.confirm_sensitive_actions:
                response = ChatResponse(
                    session_id=session_id,
                    answer=(
                        f"I can run `{name}` with these details:\n"
                        f"{args}\n\nReply with confirmation to proceed."
                    ),
                    confidence=retrieval.confidence,
                    needs_escalation=False,
                    retrieved_documents=[Citation(**c) for c in retrieval.to_citation_dicts()],
                    requires_confirmation=True,
                    pending_tool={"name": name, "arguments": args},
                    latency_ms=self._latency(started),
                )
                self._finalize(conversation, request.message, response, retrieval.context_text)
                return response

            tool_result = self.tools.execute(name, args)
            tool_used = name
            calls += 1
            llm_result = self.llm.generate(
                user_message=request.message,
                context=retrieval.context_text,
                history=history,
                tool_results=[{"tool": name, "result": tool_result}],
            )
            answer = llm_result.get("text") or answer
            tool_calls = llm_result.get("tool_calls") or []

        needs_escalation = retrieval.insufficient_context
        if not answer:
            answer = (
                "I could not generate a confident answer from the knowledge base. "
                "Would you like me to escalate this to a human support agent?"
            )
            needs_escalation = True

        if needs_escalation and "escalat" not in answer.lower():
            answer += (
                "\n\nIf this does not resolve your issue, I can escalate to a human agent."
            )

        citations = [Citation(**c) for c in retrieval.to_citation_dicts()]
        response = ChatResponse(
            session_id=session_id,
            answer=answer,
            citations=citations,
            confidence=retrieval.confidence,
            needs_escalation=needs_escalation,
            retrieved_documents=citations,
            tool_used=tool_used,
            tool_result=tool_result,
            latency_ms=self._latency(started),
        )
        self._finalize(conversation, request.message, response, retrieval.context_text)
        return response

    def _handle_tool_intent(
        self,
        conversation: Conversation,
        request: ChatRequest,
        session_id: str,
        started: float,
        intent: str,
    ) -> ChatResponse:
        history = [{"role": m.role, "content": m.content} for m in conversation.messages[-10:]]
        llm_result = self.llm.generate(
            user_message=request.message,
            history=history,
            tool_schemas=[t for t in TOOL_SCHEMAS if t["name"] == intent or True],
        )
        tool_calls = llm_result.get("tool_calls") or []
        if not tool_calls:
            # Heuristic argument extraction fallback for demos without LLM tool JSON.
            tool_calls = self._heuristic_tool_call(intent, request.message)

        if not tool_calls:
            response = ChatResponse(
                session_id=session_id,
                answer=(
                    "I can help with that ticket request. Please provide the required details "
                    "(for lookup: ticket number; for create: subject, description, category)."
                ),
                confidence=0.4,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, "")
            return response

        call = tool_calls[0]
        name = call.get("name", intent)
        args = call.get("arguments") or {}
        schema = next((t for t in TOOL_SCHEMAS if t["name"] == name), None)
        if schema and schema.get("requires_confirmation") and settings.confirm_sensitive_actions:
            response = ChatResponse(
                session_id=session_id,
                answer=(
                    f"Please confirm you want me to run `{name}` with:\n{args}\n\n"
                    "Send confirm_action=true to proceed."
                ),
                requires_confirmation=True,
                pending_tool={"name": name, "arguments": args},
                confidence=0.8,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, "")
            return response

        result = self.tools.execute(name, args)
        final = self.llm.generate(
            user_message=request.message,
            history=history,
            tool_results=[{"tool": name, "result": result}],
        )
        answer = final.get("text") or self._format_tool_confirmation(name, result)
        response = ChatResponse(
            session_id=session_id,
            answer=answer,
            confidence=1.0 if result.get("success") else 0.3,
            tool_used=name,
            tool_result=result,
            needs_escalation=not bool(result.get("success")),
            latency_ms=self._latency(started),
        )
        self._finalize(conversation, request.message, response, "")
        return response

    def _handle_escalation_intent(
        self,
        conversation: Conversation,
        request: ChatRequest,
        session_id: str,
        started: float,
    ) -> ChatResponse:
        # Create a ticket if needed, then escalate.
        create_result = self.tools.execute(
            "create_ticket",
            {
                "customer_name": self.current_user.name,
                "customer_email": self.current_user.email,
                "subject": "Human escalation request",
                "description": request.message,
                "category": "Escalation",
                "priority": "High",
            },
        )
        if not create_result.get("success"):
            response = ChatResponse(
                session_id=session_id,
                answer=(
                    "I couldn’t open an escalation ticket automatically. "
                    "Please create a ticket from the Tickets page or try again."
                ),
                needs_escalation=True,
                confidence=0.2,
                tool_result=create_result,
                latency_ms=self._latency(started),
            )
            self._finalize(conversation, request.message, response, "")
            return response

        esc = self.tools.execute(
            "escalate_ticket",
            {
                "ticket_id": create_result["ticket_number"],
                "reason": "Customer requested human support",
                "summary": request.message[:1000],
                "urgency": "High",
            },
        )
        answer = (
            f"I’ve escalated this to a human support agent. "
            f"Your ticket is {create_result['ticket_number']}. "
            "An agent will follow up using your account email."
        )
        response = ChatResponse(
            session_id=session_id,
            answer=answer,
            confidence=1.0,
            needs_escalation=True,
            tool_used="escalate_ticket",
            tool_result=esc,
            latency_ms=self._latency(started),
        )
        self._finalize(conversation, request.message, response, "")
        return response

    def _classify_intent(self, message: str) -> str:
        text = message.lower()
        if any(k in text for k in ("status of ticket", "ticket status", "lookup ticket", "check ticket")):
            return "lookup_ticket"
        if any(k in text for k in ("create a ticket", "open a ticket", "file a ticket", "new ticket")):
            return "create_ticket"
        if any(k in text for k in ("escalate", "human agent", "real person", "speak to")):
            return "escalation"
        # Ticket number pattern often implies lookup.
        if re.search(r"\bTKT-\d+\b", message, re.I):
            return "lookup_ticket"
        return "knowledge"

    def _heuristic_tool_call(self, intent: str, message: str) -> list[dict[str, Any]]:
        if intent == "lookup_ticket":
            match = re.search(r"\bTKT-\d+\b", message, re.I)
            if match:
                return [
                    {
                        "name": "lookup_ticket",
                        "arguments": {
                            "ticket_id": match.group(0).upper(),
                            "customer_email": self.current_user.email,
                        },
                    }
                ]
        if intent == "create_ticket":
            return [
                {
                    "name": "create_ticket",
                    "arguments": {
                        "customer_name": self.current_user.name,
                        "customer_email": self.current_user.email,
                        "subject": message[:80],
                        "description": message,
                        "category": "General",
                        "priority": "Medium",
                    },
                }
            ]
        return []

    @staticmethod
    def _is_vague(message: str) -> bool:
        """Very short messages with no campus topic (e.g. 'it is broken')."""
        words = re.findall(r"[a-z']+", message.lower())
        if len(words) > 6:
            return False
        if re.search(r"\bTKT-\d+\b", message, re.I):
            return False
        return not any(pattern.search(message) for pattern, _ in QUERY_EXPANSIONS)

    @staticmethod
    def _looks_like_injection(message: str) -> bool:
        return any(re.search(pattern, message, re.I) for pattern in SENSITIVE_PATTERNS)

    @staticmethod
    def _format_tool_confirmation(name: Optional[str], result: dict[str, Any]) -> str:
        if result.get("success"):
            if name == "create_ticket":
                return (
                    f"Ticket {result.get('ticket_number')} created successfully "
                    f"(status: {result.get('status')})."
                )
            if name == "escalate_ticket":
                return (
                    f"Ticket {result.get('ticket_number')} escalated "
                    f"(urgency: {result.get('urgency')})."
                )
            if name == "lookup_ticket":
                ticket = result.get("ticket") or {}
                return (
                    f"Ticket {ticket.get('ticket_number')} is {ticket.get('status')} "
                    f"with priority {ticket.get('priority')} "
                    f"(category: {ticket.get('category')})."
                )
            return "Action completed successfully."
        return f"I couldn’t complete that action: {result.get('error', 'unknown error')}"

    def _get_or_create_conversation(self, session_id: str) -> Conversation:
        conversation = (
            self.db.query(Conversation)
            .filter(Conversation.session_id == session_id)
            .first()
        )
        if conversation:
            return conversation
        conversation = Conversation(user_id=self.current_user.id, session_id=session_id)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def _add_message(self, conversation: Conversation, role: str, content: str) -> None:
        self.db.add(Message(conversation_id=conversation.id, role=role, content=content))
        self.db.commit()

    def _finalize(
        self,
        conversation: Conversation,
        query: str,
        response: ChatResponse,
        context: str,
    ) -> None:
        self._add_message(conversation, "assistant", response.answer)
        self.db.add(
            AIInteractionLog(
                session_id=response.session_id,
                query=query,
                retrieved_context=context[:5000] if context else None,
                response=response.answer,
                latency_ms=response.latency_ms,
                token_usage=None,
                was_escalated=response.needs_escalation,
            )
        )
        self.db.commit()

    @staticmethod
    def _latency(started: float) -> float:
        return round((time.perf_counter() - started) * 1000, 2)
