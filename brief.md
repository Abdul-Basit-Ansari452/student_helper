# Project Brief: Student Helper Agent (LangChain v1)

## 1. Purpose
Build a beginner-friendly AI tutor agent in Python using LangChain v1 (`create_agent`)
that helps students check course timings, look up AI terms, estimate study hours,
maintain conversation memory across turns using `thread_id`, and generate a typed
`StudyPlan` output. The v1 baseline is extended by a v2 increment that adds a local
Chainlit chat UI/server and chatbot guardrails for safer, grounded responses.

## 2. Target Users & Context
- **Primary User**: Students learning Python, AI fundamentals, and Agentic AI concepts
  who want quick, simple, accurate answers and structured study plans.
- **Developer Workflow**: Built incrementally via Spec-Driven Development (`brief.md` ->
  `AGENTS.md` -> `spec.md`, `plan.md`, `task.md`) with task-by-task implementation
  assisted by OpenCode.
- **Usage Modes (after v2)**: Users can interact via the existing CLI smoke demo
  (`main.py`) or a local browser-based Chainlit chat UI.

## 3. Core Capabilities

### v1 Baseline (Implemented)
1. **Course Schedule Lookup (`course_schedule`)**: Return class timings for a requested
   course (case-insensitive) or a clear fallback if not found.
2. **AI Term Glossary (`define_term`)**: Return a simple one-line explanation for an AI
   term (case-insensitive) or a clear fallback if not found.
3. **Study Hours Estimation (`study_hours`)**: Calculate total study hours from topic
   count and hours per topic (`topics * hours_per_topic`).
4. **Conversational Memory**: Persist session state using `InMemorySaver` and
   `thread_id` so follow-up questions within a thread retain context while separate
   threads stay isolated.
5. **Teacher Persona & Tool Usage**: Use a system prompt that frames the agent as a
   friendly Agentic AI teacher keeping explanations short and beginner-friendly while
   relying on tools for timings, definitions, and hour estimates.
6. **Structured Study Plan (`StudyPlan`)**: Provide a study plan capability using
   `response_format` backed by a Pydantic model (`topics`, `hours_per_topic`,
   `total_hours`, `tip`).

### v2 Increment (Planned): Interactive Chat UI Server & Chatbot Guardrails
7. **Interactive Chat UI & Server (Chainlit)**: Provide a local web chatbot interface
   using `chainlit` (managed via `uv add chainlit` and run via
   `uv run chainlit run ...`) so a user can open the browser, type questions, receive
   responses, and continue a per-session conversation. The Chainlit session maps to a
   LangGraph `thread_id` so memory works in the UI. Token/message streaming in the UI is
   optional when supported, but the UI must work with normal (non-streaming) responses.
8. **Domain & Grounding Guardrail**: Configure the system prompt and agent rules so the
   bot strictly stays within the Student Helper domain and relies on its tools/known data
   for course schedules, AI glossary terms, study hours, and study plans. If a course or
   term is not found in tools, or the user asks an out-of-domain/unknown question, the
   bot must NOT guess or hallucinate. It must clearly and politely say it does not have
   knowledge/records for that question and suggest what it can help with.
9. **Input & Execution Guardrails**: Validate empty/whitespace and overly long user
   inputs before invoking the agent. Add loop/call-limit protection (e.g., LangChain
   built-in call-limit middleware or equivalent safe error handling) so API failures or
   runaway tool loops return a clean, user-friendly message in the UI.

## 4. Out of Scope (Current)
- Adding a `quiz_question` tool.
- Switching model providers or adding local/alternative provider configs beyond the
  standard provider-model string convention.
- Persistent chat history beyond in-memory checkpointer state (no DB/file-based history).
- Production deployment, authentication, or multi-user hosted infrastructure.
- Advanced moderation/classifier systems beyond the v2 guardrails defined above.

## 5. Technical Constraints & Standards
- **Language & Framework**: Python with LangChain v1 (`create_agent`, `@tool`), LangGraph
  checkpointer (`InMemorySaver`), Pydantic v2 (`BaseModel`, `Field`), and Chainlit for
  the local v2 chat UI.
- **Configuration & Secrets**: Load environment variables via `python-dotenv` (`.env`);
  never commit secrets or hardcode API keys.
- **Model Interface**: Use LangChain's standard provider-model string convention so the
  model can be swapped cleanly without rewriting agent logic.
- **Code Quality**: Keep modules clean, typed, modular, and verifiable task by task.
- **Workflow & Tooling**: Use `uv` for dependency management and execution
  (`uv add`, `uv run`). Run the v2 UI with `uv run chainlit run ...`.
- **Compatibility**: v2 must not break the existing CLI smoke demo (`main.py`) or v1 tests.

## 6. Success Criteria
- All three core tools (`course_schedule`, `define_term`, `study_hours`) work as
  specified for both valid inputs and edge/fallback cases.
- Multi-turn conversation on a `thread_id` remembers prior student context without
  leaking across different `thread_id` values.
- Study plan generation returns a valid `StudyPlan` structured response with accurate
  fields and types.
- A local Chainlit UI runs via `uv run chainlit run ...`, accepts user input, displays
  agent responses, and keeps per-session memory mapped to `thread_id`.
- Empty/whitespace/overly long inputs are handled safely with clear user-friendly messages.
- Out-of-domain or unknown questions are refused politely without hallucinated facts, with
  guidance on supported Student Helper topics.
- API failures or runaway tool/model-call loops are handled safely (including call-limit
  protection) with clean user-facing errors.
- Existing `main.py` CLI smoke demo and v1 automated tests continue to pass.
- Every task in `task.md` is implemented against `spec.md` and `plan.md` and passes
  verification before moving to the next task.
