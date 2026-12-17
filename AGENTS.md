# AGENTS.md — Student Helper Agent (v1 Baseline)

## 1. Authority & Source of Truth
- `brief.md` is the established project brief and the primary source of truth for scope, goals, and constraints.
- This `AGENTS.md` defines repo rules and the working agreement for AI/agent contributors.
- `spec.md`, `plan.md`, and `task.md` will be written next. When they exist, they must align with `brief.md` and this file.
- Do **not** invent features, requirements, tools, files, or workflows that are not supported by `brief.md`.
- Do **not** pull v1 future increments into the baseline unless `brief.md` (and downstream SDD docs) are explicitly updated first.

## 2. Baseline Scope (from `brief.md`)
### In scope (v1)
- Python beginner-friendly AI tutor agent built with LangChain v1 `create_agent`.
- Core tools (all `@tool`-decorated):
  - `course_schedule`: return class timings for a requested course (case-insensitive) or a clear fallback if not found.
  - `define_term`: return a simple one-line AI term explanation (case-insensitive) or a clear fallback if not found.
  - `study_hours`: calculate total study hours as `topics * hours_per_topic`.
- Conversational memory using LangGraph `InMemorySaver` and `thread_id`:
  - Follow-up turns in the same `thread_id` retain context.
  - Different `thread_id` values remain isolated.
- Friendly Agentic AI teacher system prompt: short, beginner-friendly explanations; rely on tools for timings, definitions, and hour estimates.
- Structured study plan capability using `response_format` backed by a Pydantic v2 `StudyPlan` model with fields: `topics`, `hours_per_topic`, `total_hours`, `tip`.

### Out of scope (v1 baseline)
- `quiz_question` tool.
- Streaming responses (`agent.stream()` with `stream_mode="messages"`).
- Switching model providers or adding local/alternative provider configs beyond the standard provider-model string convention.
- Built-in middleware such as `SummarizationMiddleware`.

## 3. SDD Workflow (Required Order)
Follow Spec-Driven Development in this order:
1. **`brief.md`** — already established; read before any work.
2. **`AGENTS.md`** — repo rules/working agreement (this file); follow for all work.
3. **`spec.md`** — define what to build (behavior, inputs/outputs, edge cases, acceptance criteria) grounded in `brief.md`.
4. **`plan.md`** — define how to build it (architecture, modules, interfaces, verification approach) grounded in `spec.md`.
5. **`task.md`** — break work into small, ordered, verifiable tasks grounded in `plan.md`.
6. **Implementation** — execute `task.md` **one task at a time**.

### Workflow rules
- Read `brief.md` and this `AGENTS.md` before creating or changing SDD artifacts or code.
- When `spec.md`, `plan.md`, and `task.md` exist, read the relevant sections before implementing a task.
- Do not start implementation work until the governing task is defined in `task.md` (or the user explicitly asks to create/update the SDD docs first).
- Keep SDD artifacts concise, concrete, and testable. Avoid vague requirements.

## 4. Task-by-Task Execution Rules
- Work on **exactly one** `task.md` task at a time.
- Before coding a task:
  - Confirm the task's goal, scope, files, and acceptance/verification steps.
  - Ensure the change aligns with `brief.md` -> `spec.md` -> `plan.md`.
- During implementation:
  - Make the smallest change that satisfies the current task.
  - Do not mix unrelated refactors or future-scope features into the same task.
- After implementation:
  - Run the task's verification steps.
  - Record/confirm completion status in `task.md` only after verification passes.
  - **Do not start the next task** until the current task is implemented and verified.
- If verification fails or requirements are ambiguous, stop, report the issue, and resolve it before proceeding.

## 5. Technical Conventions (Must Follow)
### Python & code quality
- Use Python with clear, modular, typed code.
- Prefer small functions/modules with single responsibilities.
- Add type hints for function signatures, tool inputs/outputs, and Pydantic models.
- Keep behavior deterministic for tool logic (especially schedule lookup, term lookup, and hour calculation).
- Handle edge/fallback cases explicitly (e.g., unknown course/term, invalid or missing inputs as defined by spec).

### LangChain v1 agent & tools
- Build the agent using LangChain v1 `create_agent`.
- Define tools using the `@tool` decorator.
- Keep tool responsibilities aligned to brief:
  - `course_schedule`: case-insensitive course lookup; clear fallback when not found.
  - `define_term`: case-insensitive term lookup; simple one-line explanation; clear fallback when not found.
  - `study_hours`: compute `topics * hours_per_topic`.
- System prompt must present a friendly Agentic AI teacher persona, keep explanations short and beginner-friendly, and instruct the agent to use tools for timings, definitions, and hour estimates.

### Memory (LangGraph)
- Use LangGraph `InMemorySaver` as the checkpointer.
- Pass/use `thread_id` for conversation state.
- Ensure same-thread follow-ups retain context and different threads do not leak context.

### Structured output (Pydantic v2)
- Define `StudyPlan` as a Pydantic v2 `BaseModel` (use `Field` where helpful).
- Required fields: `topics`, `hours_per_topic`, `total_hours`, `tip`.
- Generate structured study plans via `response_format` using the `StudyPlan` model.
- Ensure `total_hours` is accurate for the provided inputs.

### Configuration & model interface
- Load environment variables via `python-dotenv` (e.g., `load_dotenv()`), reading config from `.env`.
- Use LangChain's standard provider-model string convention for model selection so the model can be swapped without rewriting agent logic.
- Do not hardcode secrets or provider-specific logic that breaks clean model-string swapping.

## 6. Security & Secrets Hygiene
- Never commit secrets or hardcode API keys/tokens.
- Store secrets only in `.env` (or local environment variables); keep `.env` out of version control.
- Provide/update `.env.example` with placeholder keys only when needed (no real values).
- Do not print, log, or paste secret values into chat, commits, or SDD docs.
- If a secret is accidentally exposed, stop and notify the user immediately; do not attempt to "hide" it silently.

## 7. Autonomy Boundaries (May Do vs. Must Ask/Stop)
### Agents may do autonomously (within current task scope)
- Read repository files needed to understand the task.
- Create or edit `spec.md`, `plan.md`, `task.md`, and source/test files **only when consistent with `brief.md` and the active task**.
- Add minimal, necessary dependencies/config for the v1 baseline.
- Run local verification commands/tests relevant to the current task.

### Agents must ask for confirmation before
- Changing `brief.md` scope or meaning.
- Changing accepted scope/behavior in `spec.md` after it is agreed (unless fixing an obvious typo that does not change meaning).
- Adding dependencies, tools, or architecture not required by the current v1 baseline.
- Making destructive changes (deleting files, large refactors, rewriting history) or touching files that appear to be user-owned/unrelated work.
- Introducing any out-of-scope v1 future increment.

### Agents must stop and report (no guessing)
- A required secret/config is missing or invalid (do not invent values).
- Instructions conflict across `brief.md` / `spec.md` / `plan.md` / `task.md`.
- Verification fails or cannot be run.
- A requested change would require touching `.env` secret values, exposing secrets, or skipping verification.

## 8. Verification & Definition of Done
- Every task in `task.md` must map to `spec.md`/`plan.md` and include a verification step.
- Minimum v1 verification expectations (when implemented):
  - `course_schedule`, `define_term`, and `study_hours` work for valid inputs and defined edge/fallback cases.
  - Same-`thread_id` turns retain context; different `thread_id` values do not leak context.
  - Study plan generation returns a valid `StudyPlan` structured response with accurate fields and types.
- A task is "done" only when:
  - Implementation matches the task scope and SDD docs.
  - Verification passes.
  - No secrets were exposed.
  - Any task-status update reflects the verified result.

## 9. Communication & Change Discipline
- Keep changes small, traceable, and easy to review.
- When proposing or making changes, reference the relevant task and the `brief.md` requirement it satisfies.
- Prefer explicit assumptions only when unavoidable; label them clearly and request confirmation if they affect scope or behavior.
- If a useful improvement is out of scope, record it as a future note—do not implement it in v1.
