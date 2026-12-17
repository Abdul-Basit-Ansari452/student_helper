# Tasks — Student Helper Agent (v1 Baseline + v2 Increment)

## 1. How to Use This Task List
- Source of truth: `brief.md`, `AGENTS.md`, `specs/spec.md`, `specs/plan.md`.
- Execute tasks **in order**, **one at a time**.
- Do **not** start the next task until the current task's verification passes.
- OpenCode may create/edit files, install dependencies with `uv`, write code/tests, and run verification commands. The user directs workflow and reviews/verifies results.
- All Python environment/setup/run/test commands must use `uv` (no raw global `pip`, no manual `venv` activation commands).
- If a step fails or scope is ambiguous, stop and report before continuing.

## 2. Task Status Legend
- `[ ]` Not started
- `[~]` In progress
- `[x]` Completed and verified
- `[!]` Blocked (requires user decision/fix)

---

## Task 1 — Initialize Project Skeleton with `uv`
- **Status**: [x]
- **Goal**: Create the baseline project structure and uv-managed Python environment.
- **Prerequisites**: `brief.md`, `AGENTS.md`, `specs/spec.md`, `specs/plan.md` exist; `uv` installed.
- **Scope (in)**: Project initialization, base folders/files, `.gitignore`, `.env.example`.
- **Scope (out)**: Tool/agent implementation, dependency over-installation.

### Actions / Deliverables
- Initialize uv project in repo (safe for existing files): `uv init --app` (or equivalent safe uv init).
- Ensure/create planned structure:
  - `src/student_helper/__init__.py`
  - `src/student_helper/config.py`
  - `src/student_helper/tools.py`
  - `src/student_helper/schemas.py`
  - `src/student_helper/prompts.py`
  - `src/student_helper/agent.py`
  - `tests/` directory
  - `main.py`
- Create `.env.example` with placeholder values only (e.g., `MODEL=...`, provider API key placeholder).
- Create/update `.gitignore` to exclude `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`, and common Python artifacts.

### Verification
- Run: `uv run python --version` (confirms uv-managed environment runs).
- Confirm files exist: `.env.example`, `.gitignore`, `pyproject.toml`, `src/student_helper/*.py`, `main.py`, `tests/`.
- Confirm `.env.example` contains no real secrets.

### Done when
- uv project runs successfully and baseline skeleton files/folders exist.

---

## Task 2 — Add Baseline Dependencies with `uv`
- **Status**: [x]
- **Goal**: Install minimal v1 dependencies using uv and lock them.
- **Prerequisites**: Task 1 verified.
- **Scope (in)**: Required runtime and test dependencies for v1 baseline.
- **Scope (out)**: v2-only dependencies and features beyond minimal v1 baseline.

### Actions / Deliverables
- Add runtime dependencies via uv (minimal set required by spec/plan):
  - `uv add langchain langgraph pydantic python-dotenv`
  - Add the minimal provider integration package required for the chosen provider-model string format **only if needed** by the installed LangChain v1 setup (document choice).
- Add dev dependency:
  - `uv add --dev pytest`
- Ensure `uv.lock` is created/updated.

### Verification
- Run: `uv run python -c "import langchain, langgraph, pydantic, dotenv; print('ok')"`
- Run: `uv run pytest --version`
- Confirm `pyproject.toml` and `uv.lock` reflect added dependencies.

### Done when
- Dependencies install via uv and imports/test runner work.

---

## Task 3 — Implement Deterministic Core Tools (`course_schedule`, `define_term`, `study_hours`)
- **Status**: [x]
- **Goal**: Implement the three required `@tool` functions with deterministic behavior and fallbacks.
- **Prerequisites**: Task 2 verified.
- **Scope (in)**: Tool functions, local in-code catalogs, input normalization/validation, fallback messages.
- **Scope (out)**: Agent wiring, memory, structured study-plan output.

### Actions / Deliverables
- Implement in `src/student_helper/tools.py`:
  - `course_schedule(course_name: str) -> str`
  - `define_term(term: str) -> str`
  - `study_hours(topics: int, hours_per_topic: float) -> str`
- Use `@tool` decorator for all three.
- Include minimum catalogs from `specs/spec.md`.
- Implement case-insensitive + whitespace-trim lookup.
- Implement clear fallback strings for unknown/empty inputs.
- Implement `study_hours` validation (`topics >= 1` int, `hours_per_topic > 0`) and no-crash invalid-input fallback.

### Verification
- Run: `uv run python -c "from student_helper.tools import course_schedule, define_term, study_hours; print('ok')"` (adjust import path if package layout differs; keep consistent with project).
- Manual quick checks via `uv run python -` or small snippet:
  - `course_schedule(' python basics ')` returns Python Basics schedule
  - `course_schedule('unknown')` returns fallback with available courses
  - `define_term('LLM')` returns one-line definition
  - `define_term('')` returns fallback with available terms
  - `study_hours(3, 2)` returns total 6
  - `study_hours(0, 2)` returns invalid-input fallback (no exception)

### Done when
- All three tools import and behave as specified for valid + fallback cases.

---

## Task 4 — Add Unit Tests for Core Tools
- **Status**: [x]
- **Goal**: Lock tool behavior with deterministic automated tests.
- **Prerequisites**: Task 3 verified.
- **Scope (in)**: Pytest tests for tool success/fallback/validation behavior.
- **Scope (out)**: LLM/agent integration tests.

### Actions / Deliverables
- Create `tests/test_tools.py` covering:
  - `course_schedule` valid case-insensitive match
  - `course_schedule` unknown course fallback
  - `course_schedule` empty/whitespace fallback
  - `define_term` valid case-insensitive match
  - `define_term` unknown term fallback
  - `define_term` empty/whitespace fallback
  - `study_hours` valid calculation (int/float)
  - `study_hours` invalid inputs (zero/negative topics or hours) return fallback

### Verification
- Run: `uv run pytest tests/test_tools.py -v`
- Expected: all tests pass.

### Done when
- Tool tests pass and cover required valid + edge/fallback cases.

---

## Task 5 — Implement `StudyPlan` Pydantic Schema and Tests
- **Status**: [x]
- **Goal**: Create the structured output schema required for study plan generation.
- **Prerequisites**: Task 2 verified (Task 4 recommended).
- **Scope (in)**: Pydantic v2 model, field validation, total-hours consistency validation.
- **Scope (out)**: Agent `response_format` wiring.

### Actions / Deliverables
- Implement `StudyPlan` in `src/student_helper/schemas.py` using Pydantic v2 `BaseModel` and `Field`.
- Fields (exact v1):
  - `topics: list[str]`
  - `hours_per_topic: float`
  - `total_hours: float`
  - `tip: str`
- Add validation for non-empty topics, positive hours, and accurate `total_hours`.
- Create `tests/test_study_plan.py` covering:
  - valid `StudyPlan` instance
  - invalid empty topics / non-positive hours
  - invalid/mismatched `total_hours`

### Verification
- Run: `uv run pytest tests/test_study_plan.py -v`
- Expected: all tests pass.

### Done when
- `StudyPlan` schema validates correct data and rejects invalid/mismatched data.

---

## Task 6 — Implement Config and Teacher Prompt
- **Status**: [x]
- **Goal**: Centralize env/model config and the agent's teacher persona prompt.
- **Prerequisites**: Task 1 verified.
- **Scope (in)**: `.env` loading, model config read, system prompt constant.
- **Scope (out)**: Agent construction and runtime invocation.

### Actions / Deliverables
- Implement `src/student_helper/config.py`:
  - `load_dotenv()` call (or equivalent) for `.env` loading
  - helper to read model string from env (e.g., `MODEL`) using LangChain provider-model string convention
  - clear error/message helper for missing model config (no secrets)
- Implement `src/student_helper/prompts.py`:
  - friendly Agentic AI teacher system prompt
  - short/beginner-friendly instruction
  - explicit instruction to use tools for timings, definitions, and hour estimates

### Verification
- Run: `uv run python -c "from student_helper.prompts import SYSTEM_PROMPT; assert 'friendly' in SYSTEM_PROMPT.lower(); print('ok')"`
- Run: `uv run python -c "from student_helper.config import get_model_name; print(callable(get_model_name))"`
- Confirm no secrets are hardcoded.

### Done when
- Config and prompt modules import cleanly and encode required behavior.

---

## Task 7 — Build Agent with `create_agent`, Tools, and `InMemorySaver`
- **Status**: [x]
- **Goal**: Assemble the working LangChain v1 agent with memory and tool wiring.
- **Prerequisites**: Tasks 3, 5, 6 verified.
- **Scope (in)**: Agent factory/construction, tool registration, checkpointer wiring, thread_id invocation helper.
- **Scope (out)**: Streaming UI, advanced middleware/guardrails beyond v1 baseline.

### Actions / Deliverables
- Implement `src/student_helper/agent.py`:
  - build/configure agent using LangChain v1 `create_agent`
  - register `course_schedule`, `define_term`, `study_hours`
  - use system prompt from `prompts.py`
  - configure `InMemorySaver` checkpointer
  - provide invocation helper(s) that accept user message and `thread_id`
  - provide structured study-plan helper using `response_format=StudyPlan`
- Keep model selection via config/provider-model string.
- Confirm actual `create_agent` parameter names against installed LangChain v1 API and adapt within scope.

### Verification
- Run: `uv run python -c "from student_helper.agent import build_agent; print('ok')"` (or equivalent import check)
- Run: `uv run pytest tests/test_tools.py tests/test_study_plan.py -v` (regression check)
- If live model env is configured, run a manual smoke via `uv run python main.py` or snippet to confirm agent responds; if not configured, record that live smoke is blocked by missing local env and keep deterministic tests passing.

### Done when
- Agent module constructs/wires required components and existing tests still pass.

---

## Task 8 — Add Memory Isolation Tests (`thread_id` + `InMemorySaver`)
- **Status**: [x]
- **Goal**: Verify same-thread context retention and cross-thread isolation.
- **Prerequisites**: Task 7 verified.
- **Scope (in)**: Automated tests for memory behavior.
- **Scope (out)**: Persistent memory storage.

### Actions / Deliverables
- Create `tests/test_memory.py`.
- Implement deterministic test approach (preferred): mock/fake model responses or controlled agent double to validate checkpointer/thread behavior without live API.
- Test cases:
  - same `thread_id` retains context across turns
  - different `thread_id` does not leak context
- If a live integration test is included, gate it behind env presence and keep it optional; deterministic test remains required.

### Verification
- Run: `uv run pytest tests/test_memory.py -v`
- Expected: pass for same-thread retention and different-thread isolation.

### Done when
- Memory tests pass and demonstrate `thread_id` isolation/retention.

---

## Task 9 — Add CLI/Entrypoint Smoke Flow and Structured Plan Demo
- **Status**: [x]
- **Goal**: Provide a simple manual entrypoint for user-directed smoke verification.
- **Prerequisites**: Task 7 verified; Task 8 recommended.
- **Scope (in)**: `main.py` demo flow for tools, memory, and structured study plan.
- **Scope (out)**: Web UI, streaming, advanced CLI frameworks.

### Actions / Deliverables
- Implement `main.py` with a simple runnable flow using `uv run python main.py`:
  - demo course schedule question
  - demo term definition question
  - demo study hours question
  - demo same `thread_id` follow-up
  - demo different `thread_id` isolation
  - demo structured `StudyPlan` generation via `response_format`
- Keep output short and readable.
- Handle missing model env gracefully with a clear message (no secret leakage).

### Verification
- Run (deterministic): `uv run pytest -v`
- Run (manual, when env configured): `uv run python main.py`
- Expected manual result: visible tool-backed answers, memory behavior demonstration, and valid `StudyPlan` output fields.

### Done when
- Entrypoint supports manual smoke checks and automated tests remain green.

---

## Task 10 — Final Verification & Handoff Checklist (v1 Baseline)
- **Status**: [x]
- **Goal**: Confirm v1 baseline meets spec and SDD rules before handoff.
- **Prerequisites**: Tasks 1-9 verified.
- **Scope (in)**: Final checks, cleanup, documentation/status confirmation.
- **Scope (out)**: New features or scope changes.

### Actions / Deliverables
- Run full automated test suite via uv.
- Confirm `.env` is not committed and `.env.example` has placeholders only.
- Confirm `specs/task.md` statuses reflect verified completion.
- Confirm no out-of-scope features were added (quiz tool, streaming UI beyond scope at the time, provider switching feature work, middleware beyond scope at the time).

### Verification
- Run: `uv run pytest -v`
- Run: `uv run python -m compileall src main.py` (optional but recommended)
- Manual checklist review against `specs/spec.md` v1 acceptance criteria AC-1 through AC-13.

### Done when
- All required v1 verifications pass and v1 baseline acceptance criteria are satisfied.

---

## Task 11 — Add Chainlit Dependency and UI Entrypoint Skeleton
- **Status**: [x]
- **Goal**: Add the local Chainlit UI/server foundation without breaking v1 behavior.
- **Prerequisites**: Tasks 1-10 verified; v2 spec/plan updated.
- **Scope (in)**: Chainlit dependency, minimal `app.py` skeleton, run command documentation alignment.
- **Scope (out)**: Full guardrail logic, advanced streaming, production deployment.

### Actions / Deliverables
- Add dependency via uv: `uv add chainlit`.
- Create `app.py` with a minimal Chainlit app structure:
  - `@cl.on_chat_start` handler
  - `@cl.on_message` handler
  - placeholder welcome/echo-safe response path wired for future agent integration
- Keep `main.py` unchanged in behavior.
- If needed, add minimal `.env.example` comments/placeholders only for v2 settings (no real secrets).

### Verification
- Run: `uv run python -c "import chainlit as cl; print('ok')"`
- Run: `uv run pytest -v` (regression check; v1 tests still pass)
- Run (manual): `uv run chainlit run app.py` and confirm the UI loads in browser.

### Done when
- Chainlit is installed via uv, `app.py` exists, UI launches locally, and v1 tests remain green.

---

## Task 12 — Implement Input Guardrails Module and Tests
- **Status**: [x]
- **Goal**: Add deterministic input validation and safe error-message helpers for v2.
- **Prerequisites**: Task 11 verified.
- **Scope (in)**: `guardrails.py`, config constants/helpers for max input length, deterministic tests.
- **Scope (out)**: Chainlit-agent wiring and model/API execution.

### Actions / Deliverables
- Create `src/student_helper/guardrails.py` with typed helpers, e.g.:
  - input validation for empty/whitespace
  - input validation for overly long messages (configurable max length; default 500 chars unless spec/plan updated)
  - safe user-facing error mapping helper (no secrets/tracebacks)
- Update `src/student_helper/config.py` only as needed to expose guardrail config defaults (e.g., `MAX_INPUT_CHARS`) read from env with safe fallback.
- Create `tests/test_guardrails.py` covering:
  - empty input rejected
  - whitespace-only input rejected
  - overly long input rejected
  - valid short input accepted
  - safe error mapping returns friendly message (no secret leakage)

### Verification
- Run: `uv run pytest tests/test_guardrails.py -v`
- Run: `uv run pytest -v` (regression)

### Done when
- Guardrail helpers are deterministic, tested, and ready for UI/agent integration.

---

## Task 13 — Strengthen Domain Grounding & Prompt Guardrails
- **Status**: [x]
- **Goal**: Ensure the agent refuses out-of-domain/unknown questions politely without hallucination.
- **Prerequisites**: Task 12 verified.
- **Scope (in)**: Prompt/rule updates and deterministic tests for grounded refusal behavior.
- **Scope (out)**: Chainlit UI polish/streaming.

### Actions / Deliverables
- Update `src/student_helper/prompts.py` to enforce:
  - Student Helper domain scope only (schedules, AI term definitions, study hours, study plans)
  - tool-grounded answers for supported facts/calculations
  - polite no-knowledge/no-record refusal for unknown/out-of-domain requests
  - no guessing/hallucination
  - suggestion of supported capabilities
- Add deterministic tests (new file or extend existing tests) using fake/mock model behavior where needed to confirm refusal style/conditions for out-of-domain prompts.
- Keep v1 tool-use behavior intact.

### Verification
- Run: `uv run pytest tests/test_memory.py -v` (regression on agent behavior/memory wiring)
- Run: `uv run pytest -v`
- Manual check (optional, env configured): ask an out-of-domain question via `uv run python main.py` or a small `uv run python -c ...` invocation and confirm polite refusal.

### Done when
- Prompt/guardrail rules are explicit and verified for grounded, no-hallucination refusals.

---

## Task 14 — Add Execution Safety (Call-Limit / Runtime Error Handling)
- **Status**: [x]
- **Goal**: Prevent runaway loops and return clean user-friendly failures.
- **Prerequisites**: Task 13 verified.
- **Scope (in)**: Agent invocation safety limits, error handling wrappers/helpers, deterministic tests.
- **Scope (out)**: UI session UX improvements beyond safe messages.

### Actions / Deliverables
- Update `src/student_helper/agent.py` (and `guardrails.py`/`config.py` if needed) to add loop/call-limit protection.
  - Preferred: LangChain built-in call-limit middleware in `create_agent(...)` (if supported by installed version).
  - Fallback: safe invoke limits (e.g., recursion/call caps) and explicit handling.
- Add safe error handling for API/runtime failures and limit-triggered stops.
- Ensure error messages are user-friendly and do not leak secrets/tracebacks.
- Add deterministic tests for safe error mapping/limit handling where feasible (mocked failures).

### Verification
- Run: `uv run pytest tests/test_guardrails.py -v`
- Run: `uv run pytest -v`
- Manual check (optional): simulate missing-model/API failure path and confirm clean message.

### Done when
- Agent execution has call/loop protection and safe user-facing failure behavior.

---

## Task 15 — Integrate Agent + Guardrails into Chainlit UI (Session Memory)
- **Status**: [x]
- **Goal**: Deliver a working local Chainlit chatbot that uses the agent safely with per-session memory.
- **Prerequisites**: Tasks 11-14 verified.
- **Scope (in)**: `app.py` integration with agent/guardrails, session `thread_id` mapping, UI responses/errors.
- **Scope (out)**: Production deployment, persistent storage.

### Actions / Deliverables
- Update `app.py` to:
  - initialize session state on chat start (stable `thread_id` per session)
  - validate incoming user input before agent invocation
  - invoke the agent with session `thread_id`
  - display assistant response in Chainlit
  - show friendly fallback messages for guardrail blocks and runtime/API errors
- Keep non-streaming response path working (required).
- Optional: add token/message streaming only if straightforward and stable; otherwise leave as non-streaming.

### Verification
- Run: `uv run pytest -v` (deterministic regression)
- Run (manual): `uv run chainlit run app.py`
  - ask a supported question and get a response
  - same session follow-up remembers context
  - new session does not reuse prior context
  - empty/overly long input shows friendly validation message
  - out-of-domain/unknown question gets polite no-knowledge/no-hallucination response

### Done when
- Chainlit UI works locally with session memory and guardrails, and no regressions in tests.

---

## Task 16 — Final v2 Verification, Docs Sync, and Handoff
- **Status**: [x]
- **Goal**: Confirm v2 increment meets spec/plan and preserves v1 baseline.
- **Prerequisites**: Tasks 11-15 verified.
- **Scope (in)**: Final verification, docs/status alignment, cleanup.
- **Scope (out)**: New features beyond v2 spec.

### Actions / Deliverables
- Run full deterministic test suite and compile check.
- Confirm `main.py` CLI smoke demo still works (or fails gracefully when env missing).
- Confirm Chainlit run command is documented and works (`uv run chainlit run app.py`).
- Confirm `.env` is not committed and `.env.example` remains placeholders only.
- Update `specs/task.md` statuses for completed/verified v2 tasks.
- Record any blocked live-model smoke checks if env/API key is unavailable.

### Verification
- Run: `uv run pytest -v`
- Run: `uv run python -m compileall src main.py app.py`
- Run (manual): `uv run python main.py` (live env) or confirm graceful missing-env message
- Run (manual): `uv run chainlit run app.py` and validate AC-14..AC-21 smoke scenarios

### Done when
- v2 acceptance criteria are satisfied (or explicitly documented as blocked only by missing local secrets), and v1 baseline remains intact.

## 3. Notes for Agents (Execution Discipline)
- If `create_agent` or structured-output parameter names differ in the installed LangChain v1 version, adapt implementation within scope and document the exact verified usage in code/tests.
- Prefer mocked deterministic tests for agent memory/structured responses; do not require live API calls for unit tests.
- Never write real API keys into files or logs.
- Do not break `main.py` or v1 tests while implementing v2.
- Treat streaming as optional for v2 UI; non-streaming response path is required.
- Stop if asked to implement out-of-scope future increments. Record them as future work only.
