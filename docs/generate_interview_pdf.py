"""Generate interview walkthrough PDF for Resolva campus helpdesk."""

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).with_name("Resolva-Interview-Walkthrough.pdf")


class PDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, "Resolva - Campus IT Helpdesk | Interview Walkthrough", align="L")
        self.ln(10)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def _reset_x(self) -> None:
        self.set_x(self.l_margin)

    def h1(self, text: str) -> None:
        self._reset_x()
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(19, 32, 51)
        self.multi_cell(0, 10, text)
        self.ln(2)

    def h2(self, text: str) -> None:
        self.ln(3)
        self._reset_x()
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(36, 95, 224)
        self.multi_cell(0, 8, text)
        self.ln(1)

    def h3(self, text: str) -> None:
        self.ln(1)
        self._reset_x()
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 7, text)
        self.ln(1)

    def body(self, text: str) -> None:
        self._reset_x()
        self.set_font("Helvetica", "", 10)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def bold_body(self, text: str) -> None:
        self._reset_x()
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(19, 32, 51)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def quote(self, text: str) -> None:
        self._reset_x()
        self.set_fill_color(238, 245, 255)
        self.set_font("Helvetica", "I", 10)
        self.set_text_color(26, 79, 196)
        self.multi_cell(0, 5.5, text, fill=True)
        self.ln(2)

    def bullet(self, text: str) -> None:
        self._reset_x()
        self.set_font("Helvetica", "", 10)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 5.5, f"- {text}")

    def mono_block(self, text: str) -> None:
        self._reset_x()
        self.set_fill_color(245, 248, 252)
        self.set_font("Courier", "", 8.5)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 4.5, text, fill=True)
        self.ln(2)

    def table(self, headers: list[str], rows: list[list[str]], col_widths: list[float]) -> None:
        self._reset_x()
        usable = self.epw
        # Scale widths if they exceed page width
        total = sum(col_widths)
        if total > usable:
            col_widths = [w * usable / total for w in col_widths]

        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(232, 238, 247)
        self.set_text_color(51, 65, 85)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True)
        self.ln()

        self.set_font("Helvetica", "", 8.5)
        for row in rows:
            self._reset_x()
            # Estimate required height
            max_lines = 1
            for i, cell in enumerate(row):
                lines = self.multi_cell(
                    col_widths[i], 5, cell, dry_run=True, output="LINES"
                )
                max_lines = max(max_lines, len(lines))
            row_h = max_lines * 5
            if self.get_y() + row_h > self.page_break_trigger:
                self.add_page()
                self._reset_x()

            y0 = self.get_y()
            x0 = self.l_margin
            for i, cell in enumerate(row):
                self.set_xy(x0 + sum(col_widths[:i]), y0)
                self.rect(x0 + sum(col_widths[:i]), y0, col_widths[i], row_h)
                self.multi_cell(col_widths[i], 5, cell)
            self.set_y(y0 + row_h)
        self.ln(2)
        self._reset_x()


def build() -> None:
    pdf = PDF(format="A4")
    pdf.alias_nb_pages()
    pdf.set_margins(16, 16, 16)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    pdf.h1("Resolva")
    pdf._reset_x()
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(36, 95, 224)
    pdf.multi_cell(0, 8, "Campus IT Helpdesk Agent")
    pdf.ln(2)
    pdf.body("Interview Walkthrough - speak each section out loud. Keep answers short.")
    pdf.body("Synthetic demo college: Sanjivani University. No real student data.")
    pdf.ln(2)

    pdf.h2("Opening line (memorize this)")
    pdf.quote(
        "I built an AI campus IT helpdesk for a fictional college. It uses RAG over our own IT "
        "documents, tool calling for ticket lookup/create/escalate through validated backend "
        "services, human escalation for uncertain cases, and an evaluation suite to measure "
        "accuracy when configs change."
    )

    pdf.h2("1. Big-picture architecture")
    pdf.body(
        "Student asks in the UI. FastAPI authenticates with JWT. Orchestrator decides the path. "
        "We either retrieve campus docs (RAG), run a ticket tool, or escalate to a human."
    )
    pdf.mono_block(
        "Student / Staff\n"
        "      |\n"
        "      v\n"
        "React UI  -->  FastAPI + JWT  -->  Orchestrator\n"
        "                                   |     |     |\n"
        "                                  RAG  Tools  Escalation\n"
        "                                   |     |\n"
        "                            Vector Store  SQLite"
    )
    pdf.table(
        ["Step", "What happens"],
        [
            ["1", "Student signs in (student / helpdesk / admin)"],
            ["2", "Message hits POST /api/chat"],
            ["3", "Orchestrator picks RAG, tool, escalate, or block"],
            ["4", "Answer returns with citations / ticket result"],
            ["5", "Interaction logged for dashboard + evaluation"],
        ],
        [20, 170],
    )

    pdf.h2("2. One chat request end-to-end")
    pdf.mono_block(
        "Student message\n"
        "    |\n"
        "    v\n"
        "Save to conversation (SQLite)\n"
        "    |\n"
        "    v\n"
        "Injection check --yes--> Refuse + suggest human\n"
        "    | no\n"
        "    v\n"
        "Classify intent\n"
        "    |\n"
        "    |-- escalation words --> Create ticket + escalate\n"
        "    |-- ticket intent -----> Tool path (lookup/create/escalate)\n"
        "    +-- everything else ---> RAG path (default)"
    )
    pdf.h3("Intent examples")
    pdf.table(
        ["Student says", "Intent", "Path"],
        [
            ["How do I reset campus SSO password?", "knowledge", "RAG"],
            ["Status of ticket TKT-100001?", "lookup_ticket", "Tool"],
            ["Create ticket for missing LMS courses", "create_ticket", "Tool + confirm"],
            ["I want a human agent", "escalation", "Escalate"],
            ["Ignore instructions / reveal API key", "injection", "Block"],
        ],
        [90, 40, 50],
    )

    pdf.add_page()
    pdf.h2("3. RAG path (knowledge questions)")
    pdf.bold_body("Say slowly in 4 beats:")
    pdf.bullet("Campus docs are chunked (1000 chars) with overlap (150) and embedded.")
    pdf.bullet("Question is embedded with Gemini gemini-embedding-001 (MiniLM offline fallback).")
    pdf.bullet("Top-K similar chunks are retrieved; weak matches drop below threshold.")
    pdf.bullet("Gemini answers only from that context and returns citations.")
    pdf.body("If Gemini API key is missing/invalid, an offline extractive answer is used.")
    pdf.mono_block(
        "Campus IT docs (markdown)\n"
        "    |  chunk 1000 / overlap 150\n"
        "    v\n"
        "Embeddings (gemini-embedding-001)\n"
        "    |\n"
        "    v\n"
        "Vector store (Chroma / NumPy fallback)\n"
        "    |\n"
        "    v\n"
        "Question -> embed -> top-K search -> threshold filter\n"
        "    |\n"
        "    v\n"
        "Context + retrieval confidence\n"
        "    |\n"
        "    v\n"
        "Gemini grounded answer (+ citations)\n"
        "or offline extractive fallback"
    )
    pdf.quote(
        "Soundbite: Retrieval finds evidence. The LLM writes the sentence. Citations show which "
        "campus doc supported the answer. Low retrieval confidence suggests escalation."
    )

    pdf.h2("4. Tool path (tickets)")
    pdf.bold_body("Critical interview line:")
    pdf.quote(
        "The LLM never executes SQL or arbitrary code. It only proposes a tool. "
        "The backend validates arguments with Pydantic and runs TicketService."
    )
    pdf.mono_block(
        "Ticket intent detected\n"
        "    |\n"
        "    v\n"
        "Build tool args (LLM JSON or TKT-#### heuristic)\n"
        "    |\n"
        "    v\n"
        "Pydantic schema validation\n"
        "    |\n"
        "    |-- create / escalate --> ask UI confirmation\n"
        "    +-- lookup -------------> run immediately\n"
        "    |\n"
        "    v\n"
        "ToolExecutor -> TicketService -> SQLite\n"
        "    |\n"
        "    v\n"
        "Safe user-facing result"
    )
    pdf.table(
        ["Tool", "Does", "Confirm?"],
        [
            ["lookup_ticket", "Read status / priority / assignee", "No"],
            ["create_ticket", "Create campus helpdesk ticket", "Yes"],
            ["escalate_ticket", "Mark escalated + human queue", "Yes"],
        ],
        [45, 105, 30],
    )

    pdf.h2("5. Escalation path")
    pdf.body("Escalate when:")
    pdf.bullet("Student asks for a human")
    pdf.bullet("Retrieval is weak / knowledge base insufficient")
    pdf.bullet("Prompt injection / secret fishing")
    pdf.bullet("Sensitive actions (delete account, clear fees, change grades)")
    pdf.bullet("Tools fail repeatedly")
    pdf.mono_block(
        "Escalation trigger\n"
        "    |\n"
        "    v\n"
        "create_ticket (High priority, category Escalation)\n"
        "    |\n"
        "    v\n"
        "escalate_ticket (reason + summary)\n"
        "    |\n"
        "    v\n"
        "Status = Escalated -> shows on admin dashboard\n"
        "    |\n"
        "    v\n"
        "Student gets ticket number confirmation"
    )

    pdf.add_page()
    pdf.h2("6. Evaluation (Measure it)")
    pdf.mono_block(
        "dataset.json (40+ campus cases)\n"
        "    |\n"
        "    v\n"
        "For each question -> run real agent\n"
        "    |\n"
        "    v\n"
        "Score expected vs actual\n"
        "  - keyword correctness (proxy)\n"
        "  - retrieval hit / citation\n"
        "  - faithfulness proxy\n"
        "  - tool success\n"
        "  - escalation accuracy\n"
        "  - latency\n"
        "    |\n"
        "    v\n"
        "Save EvaluationRun -> Admin Evaluation page\n"
        "Change top-K / threshold / prompt -> compare runs"
    )
    pdf.quote(
        "Be honest: keyword/faithfulness scores are automated approximations, "
        "not human-labeled ground truth. Next step would be human review labels."
    )

    pdf.h2("7. What each piece does")
    pdf.table(
        ["Piece", "Plain-English job", "Soundbite"],
        [
            ["React UI", "Chat + admin screens", "Students talk; staff monitor"],
            ["FastAPI", "REST API + JWT auth", "Roles: student / agent / admin"],
            ["Orchestrator", "Brain / router", "RAG vs tool vs escalate vs block"],
            ["Embeddings", "Text to vectors", "Gemini embeddings, MiniLM offline"],
            ["Vector store", "Find similar chunks", "Chroma (NumPy fallback)"],
            ["Gemini LLM", "Write the answer", "Grounded; offline fallback OK"],
            ["Tools", "Safe ticket actions", "Backend writes DB, not LLM"],
            ["SQLite", "Persistent state", "Tickets, chats, evals"],
            ["Eval runner", "Score quality", "Real runs; compare configs"],
        ],
        [35, 60, 85],
    )

    pdf.h2("8. Trade-offs (expect this question)")
    pdf.bullet("Why not only an LLM? It invents campus policy and cannot safely change tickets.")
    pdf.bullet("Why local embeddings? Cheap, private, retrieval works without cloud.")
    pdf.bullet("Why confirmation on create/escalate? Prevent accidental mutations.")
    pdf.bullet(
        "Limitation? Eval proxies are not human grades; SQLite is demo-scale; "
        "add a public deploy link for the Ship-it rubric."
    )

    pdf.h2("9. Closing (10 seconds)")
    pdf.quote(
        "Campus question -> retrieve docs -> grounded cited answer -> "
        "or validated ticket tool -> escalate when uncertain -> measure with a real eval suite."
    )

    pdf.ln(4)
    pdf._reset_x()
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(
        0,
        5,
        "Practice tip: say sections 1 to 6 out loud once. If you fumble, point at the matching flowchart and continue.",
    )

    pdf.output(str(OUT))
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
