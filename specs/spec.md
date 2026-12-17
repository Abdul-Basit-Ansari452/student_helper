# Spec — Student Helper Agent (v1 Baseline + v2 Increment)

## 1. Overview
- **Project**: Student Helper Agent (LangChain v1)
- **Purpose**: Build a beginner-friendly Python AI tutor agent that helps students check course timings, look up AI terms, estimate study hours, remember conversation context within a thread, and generate a typed study plan.
- **Current status**: v1 baseline is implemented and verified (Tasks 1-10 complete). This spec extends the baseline with a planned **v2 Increment: Interactive Chat UI Server & Chatbot Guardrails**.
- **Source of truth**: This spec is grounded in `brief.md` and must follow `AGENTS.md`.
- **Workflow context**: SDD order remains `brief.md` -> `AGENTS.md` -> `spec.md` -> `plan.md` -> `task.md` -> task-by-task implementation. OpenCode performs implementation actions (file creation, `uv` commands, code/tests, verification runs) based on user prompts; the user directs workflow and reviews/verifies each step.

## 2. Goals

### v1 Baseline Goals (preserved)
- Provide a working LangChain v1 agent created with `create_agent`.
- Expose exactly three core tools: `course_schedule`, `define_term`, `study_hours`.
- Maintain per-thread conversational memory using LangGraph `InMemorySaver` and `thread_id`.
- Use a friendly Agentic AI teacher system prompt that keeps answers short and beginner-friendly and uses tools for timings, definitions, and hour estimates.
- Generate a structured `StudyPlan` output using Pydantic v2 and `response_format`.

### v2 Increment Goals (planned)
- Provide a local browser-based chat UI/server using Chainlit.
- Keep the existing CLI smoke demo (`main.py`) working and keep v1 tests passing.
- Add chatbot guardrails: domain grounding/no-hallucination, input validation, and safe execution/call-limit handling with user-friendly UI messages.

## 3. In Scope

### v1 Baseline (in scope, implemented)
- Python implementation using LangChain v1 (`create_agent`, `@tool`), LangGraph `InMemorySaver`, and Pydantic v2 (`BaseModel`, `Field`).
- Local in-code data sources for course schedules and AI term definitions (deterministic, no external DB).
- Case-insensitive lookups for course names and AI terms.
- Clear fallback responses for unknown courses/terms and invalid tool inputs.
- Environment configuration via `.env` loaded with `python-dotenv`.
- Model selection via LangChain standard provider-model string convention (configurable, no provider-specific rewrite).
- Automated verification via `uv run` commands/tests.

### v2 Increment (in scope, planned)
- Chainlit local web chat UI/server for the Student Helper agent.
- Per-session UI conversation memory mapped to LangGraph `thread_id`.
- Optional token/message streaming in Chainlit UI when supported; normal non-streaming responses must work.
- Domain/grounding guardrails in prompt/agent behavior.
- Input validation (empty/whitespace/overly long) before agent invocation.
- Execution guardrails (API failure handling and loop/call-limit protection) with clean user-facing messages.

## 4. Out of Scope (Current)
The following remain out of scope unless `brief.md` and downstream SDD docs are explicitly updated again:
- `quiz_question` tool.
- Switching model providers or adding local/alternative provider configs beyond the standard provider-model string convention.
- Persistent chat history beyond in-memory checkpointer state (no database/file-based chat history).
- Production deployment, authentication, or multi-user hosted infrastructure.
- Advanced moderation/classifier systems beyond the v2 guardrails defined in this spec.
- Breaking changes to `main.py` CLI smoke demo or v1 deterministic tests.

## 5. Functional Requirements (FR)

### FR-1 Agent Construction (v1, preserved)
- **FR-1.1**: The system shall create the tutor agent using LangChain v1 `create_agent`.
- **FR-1.2**: The agent shall be configured with a system prompt that establishes a friendly Agentic AI teacher persona.
- **FR-1.3**: The system prompt shall instruct the agent to keep explanations short and beginner-friendly.
- **FR-1.4**: The system prompt shall instruct the agent to use tools for course timings, term definitions, and study-hour estimates (rather than guessing these facts).
- **FR-1.5**: The agent shall be wired with the three core tools (`course_schedule`, `define_term`, `study_hours`).

### FR-2 Tool: `course_schedule` (v1, preserved)
- **FR-2.1**: The tool shall be defined using the LangChain `@tool` decorator and named `course_schedule`.
- **FR-2.2**: Input: `course_name: str` (the course name to look up).
- **FR-2.3**: Lookup shall be case-insensitive and ignore leading/trailing whitespace.
- **FR-2.4**: When a matching course exists, the tool shall return the course timing/schedule string for that course.
- **FR-2.5**: When no matching course exists, the tool shall return a clear fallback string: `Course not found. Available courses: <comma-separated course names>.`
- **FR-2.6**: When `course_name` is empty/whitespace, the tool shall return a clear fallback string: `Please provide a course name. Available courses: <comma-separated course names>.`
- **FR-2.7**: The v1 course catalog shall be deterministic and defined in code. Minimum catalog (v1 baseline):
  - `Python Basics` -> `Monday and Wednesday, 6:00 PM - 7:30 PM`
  - `AI Fundamentals` -> `Tuesday and Thursday, 5:00 PM - 6:30 PM`
  - `Agentic AI` -> `Saturday, 10:00 AM - 12:00 PM`

### FR-3 Tool: `define_term` (v1, preserved)
- **FR-3.1**: The tool shall be defined using the LangChain `@tool` decorator and named `define_term`.
- **FR-3.2**: Input: `term: str` (the AI term to define).
- **FR-3.3**: Lookup shall be case-insensitive and ignore leading/trailing whitespace.
- **FR-3.4**: When a matching term exists, the tool shall return a simple one-line explanation.
- **FR-3.5**: When no matching term exists, the tool shall return a clear fallback string: `Term not found. Available terms: <comma-separated term names>.`
- **FR-3.6**: When `term` is empty/whitespace, the tool shall return a clear fallback string: `Please provide a term to define. Available terms: <comma-separated term names>.`
- **FR-3.7**: The v1 glossary shall be deterministic and defined in code. Minimum glossary (v1 baseline):
  - `agent` -> `An agent is an AI system that can use tools and steps to achieve a goal.`
  - `llm` -> `An LLM is a large language model that predicts and generates text from input.`
  - `prompt` -> `A prompt is the instruction or input you give an AI model.`
  - `tool` -> `A tool is a function an agent can call to perform a specific task.`

### FR-4 Tool: `study_hours` (v1, preserved)
- **FR-4.1**: The tool shall be defined using the LangChain `@tool` decorator and named `study_hours`.
- **FR-4.2**: Inputs: `topics: int` (number of topics), `hours_per_topic: float` (hours per topic).
- **FR-4.3**: The tool shall calculate total study hours as `topics * hours_per_topic`.
- **FR-4.4**: The tool shall return a clear result string that includes the inputs and computed total (e.g., `Topics: 3, Hours per topic: 2.0, Total study hours: 6.0`).
- **FR-4.5**: The tool shall validate inputs:
  - `topics` must be an integer >= 1.
  - `hours_per_topic` must be a number > 0.
- **FR-4.6**: For invalid inputs, the tool shall return a clear fallback/error string (no crash), such as `Invalid input. Please provide topics as a positive integer and hours_per_topic as a positive number.`

### FR-5 Conversational Memory (v1, preserved)
- **FR-5.1**: The agent shall use LangGraph `InMemorySaver` as the checkpointer.
- **FR-5.2**: Each agent invocation shall accept/pass a `thread_id` in the runtime/config used by the checkpointer.
- **FR-5.3**: Follow-up messages in the same `thread_id` shall retain prior conversation context.
- **FR-5.4**: Messages in different `thread_id` values shall not leak context to each other.
- **FR-5.5**: Memory is in-memory only (state resets when the process ends).

### FR-6 Structured Study Plan Output (`StudyPlan`) (v1, preserved)
- **FR-6.1**: The system shall define a Pydantic v2 `StudyPlan` model using `BaseModel` (and `Field` where helpful).
- **FR-6.2**: `StudyPlan` shall include exactly these fields (v1 baseline):
  - `topics: list[str]` — list of study topic names (at least 1 item).
  - `hours_per_topic: float` — planned hours per topic (greater than 0).
  - `total_hours: float` — total planned hours.
  - `tip: str` — short beginner-friendly study tip.
- **FR-6.3**: `total_hours` shall be accurate for the plan values (`hours_per_topic * len(topics)`).
- **FR-6.4**: The agent shall support structured study plan generation using `response_format` with the `StudyPlan` model.
- **FR-6.5**: The structured response shall be a valid `StudyPlan` instance (or equivalent validated structured output) with correct field types.

### FR-7 Configuration & Environment (v1, preserved)
- **FR-7.1**: The project shall load environment variables from `.env` using `python-dotenv` (`load_dotenv()`).
- **FR-7.2**: Secrets/API keys shall be read from environment variables, never hardcoded.
- **FR-7.3**: A `.env.example` file shall document required environment variable names with placeholder values only.
- **FR-7.4**: The model shall be configured using LangChain's standard provider-model string convention (e.g., via an env var such as `MODEL`), allowing model swap without rewriting agent logic.
- **FR-7.5**: `.env` shall be excluded from version control.

### FR-8 Interactive Chat UI & Server (Chainlit) (v2, planned)
- **FR-8.1**: The project shall include a local Chainlit app entrypoint (e.g., `app.py`) for browser-based chat.
- **FR-8.2**: The Chainlit app shall be runnable via `uv run chainlit run app.py` (or the documented local equivalent in repo root).
- **FR-8.3**: The UI shall accept user text input and display assistant responses.
- **FR-8.4**: The Chainlit session shall map to a stable per-session LangGraph `thread_id` so follow-up messages in the same browser session retain context.
- **FR-8.5**: A new Chainlit session shall use a different `thread_id` (no cross-session leakage).
- **FR-8.6**: Token/message streaming in the UI is optional when supported by the configured model/runtime; the UI must still function with normal non-streaming responses.
- **FR-8.7**: The Chainlit UI shall present clear, user-friendly error messages for missing config, invalid input, or agent/runtime failures (no raw stack traces to end users).
- **FR-8.8**: Existing `main.py` CLI smoke demo shall remain functional.

### FR-9 Chatbot Guardrails & Safe Execution (v2, planned)
- **FR-9.1 (Domain & Grounding)**: The system prompt/agent rules shall restrict the assistant to the Student Helper domain: course schedules, AI glossary terms, study hours, and study plans.
- **FR-9.2 (No Hallucination)**: For out-of-domain questions, unknown courses/terms not found by tools, or questions without grounded tool/data support, the assistant shall not guess. It shall clearly and politely state it does not have that knowledge/record and suggest supported topics/capabilities.
- **FR-9.3 (Input Validation - Empty/Whitespace)**: Empty or whitespace-only user input shall be rejected before agent invocation with a clear, friendly message.
- **FR-9.4 (Input Validation - Length)**: Overly long user input shall be rejected before agent invocation with a clear, friendly message. The max length shall be defined as a configurable constant (default documented in plan/tasks).
- **FR-9.5 (Call/Loop Limit Protection)**: The agent shall include loop/call-limit protection (LangChain built-in call-limit middleware when available, or equivalent safe guard) to prevent runaway tool/model loops.
- **FR-9.6 (Failure Handling)**: API failures, tool/runtime exceptions, or guardrail-triggered execution stops shall return a clean user-friendly message in the Chainlit UI and a clear non-crashing error path in CLI/helper calls where applicable.
- **FR-9.7 (No Secret Leakage)**: Guardrail and error messages shall not expose secrets, API keys, or raw sensitive configuration values.

## 6. Non-Functional Requirements (NFR)
- **NFR-1 (Modularity)**: Code shall be organized into small, focused modules (tools, schema/model, agent setup, prompts/config, guardrails, entrypoints/UI) with clear responsibilities.
- **NFR-2 (Typing)**: Public functions, tool functions, and Pydantic models shall use type hints.
- **NFR-3 (Determinism)**: Core tool logic and guardrail validation logic shall be deterministic and testable without network calls.
- **NFR-4 (Beginner-friendly behavior)**: Agent and UI messages shall be short, clear, and friendly.
- **NFR-5 (Secret hygiene)**: No secrets in code, logs, tests, or committed files.
- **NFR-6 (uv-only Python workflow)**: All Python environment setup, dependency installation, execution, and verification shall use `uv` commands (e.g., `uv init`/`uv venv`, `uv add`, `uv run`). Do not use raw global `pip` or manual `venv` activation commands.
- **NFR-7 (Verifiability)**: Every task in `task.md` shall have explicit verification steps; implementation proceeds one task at a time.
- **NFR-8 (Backward compatibility)**: v2 shall not break `main.py` or existing v1 tests.
- **NFR-9 (Safe failure)**: Guardrail failures and runtime errors shall fail safely with user-friendly messages (no crashes in UI handler paths).

## 7. Tool / Interface Summary

| Interface | Type | Inputs | Success behavior | Guardrail/Fallback behavior |
|---|---|---|---|---|
| `course_schedule` | `@tool` | `course_name: str` | Return schedule for case-insensitive match | Clear "not found" / "please provide" message including available courses |
| `define_term` | `@tool` | `term: str` | Return one-line definition for case-insensitive match | Clear "not found" / "please provide" message including available terms |
| `study_hours` | `@tool` | `topics: int`, `hours_per_topic: float` | Return total as `topics * hours_per_topic` | Clear invalid-input message (no crash) |
| Chainlit chat input | UI message | user text | Agent responds in UI; session maps to `thread_id` | Empty/too-long input blocked before invoke; friendly error on runtime failure |
| Agent guardrails | prompt + validation + call-limit/error handling | user text + runtime state | Grounded, in-domain answer or supported study-plan response | Polite refusal for out-of-domain/unknown questions; no hallucination; safe loop/API failure message |

## 8. Data & State Rules
- Course catalog and glossary remain local, static, in-code data.
- Conversation state is stored only in `InMemorySaver` memory keyed by runtime thread configuration (`thread_id`).
- Chainlit session-to-`thread_id` mapping is in-memory for the running app process only.
- No secrets or personal data are persisted to disk by the application.

## 9. Acceptance Criteria (Testable)

### v1 Baseline Acceptance Criteria (preserved)
- **AC-1**: Running the project setup/verification commands via `uv` succeeds as documented in `task.md`.
- **AC-2**: `course_schedule` returns correct timings for known courses using case-insensitive input (e.g., `python basics`, ` AGENTIC AI `).
- **AC-3**: `course_schedule` returns the defined fallback message for unknown or empty course input.
- **AC-4**: `define_term` returns correct one-line definitions for known terms using case-insensitive input.
- **AC-5**: `define_term` returns the defined fallback message for unknown or empty term input.
- **AC-6**: `study_hours` returns correct totals for valid inputs, including integer/float hours (e.g., `3, 2` -> `6`).
- **AC-7**: `study_hours` returns a clear fallback/error message for invalid inputs (e.g., `0` topics, negative hours) without raising an unhandled exception.
- **AC-8**: With the same `thread_id`, a follow-up turn can use prior context from earlier turns (memory retained).
- **AC-9**: With different `thread_id` values, context does not leak between conversations.
- **AC-10**: Study plan generation returns a valid `StudyPlan` structured output with fields `topics`, `hours_per_topic`, `total_hours`, `tip` and correct types.
- **AC-11**: `StudyPlan.total_hours` equals `hours_per_topic * len(topics)` for the generated plan.
- **AC-12**: Agent uses the teacher persona and tool-based approach (timings/definitions/hour estimates are handled via tools).
- **AC-13**: No secrets are hardcoded; `.env.example` exists; `.env` is ignored.

### v2 Increment Acceptance Criteria (planned)
- **AC-14**: Chainlit dependency is installed via `uv` and the app runs locally via `uv run chainlit run app.py` (documented command).
- **AC-15**: User can open the Chainlit UI, send a message, and receive an assistant response.
- **AC-16**: The same Chainlit browser session retains context across turns using a stable session-mapped `thread_id`.
- **AC-17**: A new Chainlit session uses a different `thread_id` and does not leak prior session context.
- **AC-18**: Empty/whitespace and overly long inputs are blocked before agent invocation with clear, friendly messages.
- **AC-19**: Out-of-domain or unknown questions (including unknown course/term requests not found by tools) receive a polite "no knowledge/records" style response that does not hallucinate and suggests supported topics.
- **AC-20**: Loop/call-limit protection and API/runtime error handling return clean user-friendly messages (no raw traceback to UI user).
- **AC-21**: Existing `main.py` CLI smoke demo and all v1 automated tests still pass after v2 changes.

## 10. Assumptions & Constraints
- Python and `uv` are available on the development machine.
- A valid model provider API key will be supplied by the user in local `.env` when live agent/Chainlit runs are performed; agents must not invent or request secrets in files.
- LangChain v1 / LangGraph / Chainlit APIs used must match installed package versions; implementation tasks will verify imports and runtime behavior.
- Streaming in Chainlit is optional and depends on model/runtime support; non-streaming response path is required.
- The course/term catalogs remain the minimum v1 deterministic sets unless explicitly expanded by a future spec update.

## 11. Agent Execution Model (SDD)
- **OpenCode (agent) responsibilities**: create/update SDD docs, create/edit files, install dependencies via `uv`, write code/tests, run verification commands, and report results.
- **User responsibilities**: direct workflow, provide decisions when scope/behavior is ambiguous, supply local secrets in `.env` manually if needed, and review/verify outcomes.
- **Execution rule**: implement and verify one `task.md` task at a time; do not skip ahead.

## 12. Future Increments (Not in Current Scope)
- Add `quiz_question` tool.
- Add persistent conversation storage (DB/file) across process restarts.
- Add provider switching/local provider configuration enhancements beyond standard provider-model string convention.
- Add advanced moderation/classifier guardrails beyond the v2 rules defined here.
- Production deployment/auth/multi-user hosting.
These remain future work and require explicit SDD updates before implementation.
