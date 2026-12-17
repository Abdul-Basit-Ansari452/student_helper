# Plan — Student Helper Agent (v1 Baseline + v2 Increment)

## 1. Planning Context
- **Inputs**: `brief.md` (scope authority), `AGENTS.md` (working rules), `specs/spec.md` (requirements).
- **Current state**: v1 baseline (Tasks 1-10) is implemented and verified.
- **Next goal**: Implement **v2 Increment: Interactive Chat UI Server & Chatbot Guardrails** without breaking v1 CLI/tests.
- **Execution model**: OpenCode creates/edits files, runs `uv` commands, writes code/tests, and executes verification. The user directs priorities and reviews each step. No task is started before the previous task is verified.

## 2. Architecture Overview

### 2.1 High-level design (v1 + v2)
The system remains a small modular Python application, extended with a UI/guardrail layer:

1. **Config layer** (`config.py`): loads `.env` and exposes model/runtime settings and guardrail limits (e.g., max input length).
2. **Tool layer** (`tools.py`): deterministic `@tool` functions for schedule lookup, term lookup, and study-hour calculation.
3. **Schema layer** (`schemas.py`): Pydantic v2 `StudyPlan` model used for structured output.
4. **Prompt layer** (`prompts.py`): teacher persona + domain-grounding/no-hallucination rules.
5. **Guardrails layer** (`guardrails.py`, planned in v2): input validation and safe user-facing error mapping helpers.
6. **Agent layer** (`agent.py`): LangChain v1 `create_agent` configured with system prompt, tools, `InMemorySaver` checkpointer, structured-output support, and call-limit/execution guardrails.
7. **Entrypoints**:
   - `main.py` (existing CLI smoke demo, preserved)
   - `app.py` (new Chainlit UI/server entrypoint)

### 2.2 Runtime flow (CLI, preserved)
1. Load `.env` and config.
2. Build/reuse agent with `InMemorySaver`.
3. Invoke with message + `thread_id`.
4. Return tool-backed/structured responses.
5. Handle missing config gracefully (existing behavior preserved).

### 2.3 Runtime flow (Chainlit UI, v2)
1. Chainlit app starts (`uv run chainlit run app.py`).
2. On chat start, create a session-scoped `thread_id` (store in Chainlit user session) and initialize/reuse agent resources.
3. On each user message:
   - validate input (empty/whitespace, overly long) before agent invocation
   - if invalid, return friendly message immediately (no agent call)
   - if valid, invoke agent with mapped `thread_id`
4. Agent responds using tools/prompt rules; for out-of-domain/unknown questions it must politely refuse to guess and suggest supported topics.
5. UI displays response (normal non-streaming path required; optional token/message streaming enhancement if supported).
6. On API/runtime/tool-loop errors, catch and return clean user-friendly error (no traceback/secret leakage).

## 3. Module Layout (Planned)

```text
student_helper/
├── .env.example
├── .gitignore
├── AGENTS.md
├── brief.md
├── pyproject.toml              # uv-managed
├── uv.lock                     # uv-managed
├── main.py                     # existing CLI smoke demo (must keep working)
├── app.py                      # NEW (v2): Chainlit UI/server entrypoint
├── specs/
│   ├── spec.md
│   ├── plan.md
│   └── task.md
├── src/
│   └── student_helper/
│       ├── __init__.py
│       ├── config.py           # env/model config + guardrail settings
│       ├── tools.py            # @tool definitions + local catalogs
│       ├── schemas.py          # Pydantic StudyPlan model
│       ├── prompts.py          # teacher persona + grounding/guardrail instructions
│       ├── guardrails.py       # NEW (v2): input validation + safe error helpers
│       └── agent.py            # agent factory / invocation helpers / call-limit wiring
└── tests/
    ├── test_tools.py           # existing deterministic tool tests
    ├── test_study_plan.py      # existing schema tests
    ├── test_memory.py          # existing thread memory isolation tests
    └── test_guardrails.py      # NEW (v2): input/guardrail behavior tests (deterministic)
```

Notes:
- `app.py` stays thin (UI wiring/session mapping) and delegates logic to `student_helper` modules.
- If Chainlit requires a specific filename/location convention, adapt path minimally while keeping the documented `uv run chainlit run ...` command accurate.

## 4. Technical Design

### 4.1 LangChain v1 agent (`create_agent`) (preserved + extended)
- Continue using `create_agent` from LangChain v1.
- Base config remains:
  - `model` (provider-model string from config/env)
  - `tools=[course_schedule, define_term, study_hours]`
  - `system_prompt=SYSTEM_PROMPT`
  - `checkpointer=InMemorySaver()` (or injected/shared instance)
- v2 extension:
  - add call-limit protection using LangChain built-in middleware when available in installed version (preferred), otherwise implement equivalent safe guard in invocation path.
  - keep `response_format=StudyPlan` support for structured study-plan requests.

### 4.2 Prompt / domain grounding guardrails (v2)
Update `prompts.py` to include explicit rules:
- Stay within Student Helper domain only (course schedules, AI glossary terms, study hours, study plans).
- Use tools for supported factual lookups/calculations.
- If tool/data does not contain the answer, or the question is out of domain/unknown, respond politely that the assistant does not have that knowledge/record.
- Do not guess or hallucinate facts, schedules, definitions, or external info.
- Suggest what the assistant *can* help with (the 4 supported capabilities).
- Keep responses short, clear, beginner-friendly.

### 4.3 Input & execution guardrails (v2)
Create `guardrails.py` (deterministic helpers), e.g.:
- `validate_user_input(text: str, max_chars: int = 500) -> tuple[bool, str | None]`
  - rejects empty/whitespace
  - rejects overly long input
  - returns friendly user-facing message
- `safe_user_error_message(error: Exception) -> str`
  - maps known failure classes to clean messages (missing model config, call-limit/recursion stop, generic API/runtime failure)
  - never includes secrets or raw traceback

Implementation notes:
- Guardrails run **before** agent invocation in both `app.py` and any reusable helper path used by UI.
- `main.py` may reuse helpers only if behavior remains compatible; CLI smoke flow must not break.

### 4.4 Chainlit UI/server design (v2)
`app.py` responsibilities:
- Load env/config and build/reuse an agent.
- On `@cl.on_chat_start`:
  - generate/store a session `thread_id` (e.g., UUID) in `cl.user_session`
  - optionally send a short welcome message listing supported help areas
- On `@cl.on_message`:
  - read incoming text
  - run input validation guardrail
  - invoke agent with `thread_id`
  - send response text
- Optional streaming:
  - if implemented, use Chainlit streaming/message update APIs and LangChain streaming only when compatible
  - keep a fallback non-streaming path as the required baseline
- Error handling:
  - catch exceptions and return friendly messages (config missing, API failure, call-limit reached)

### 4.5 Memory mapping (`thread_id`) in UI (v2)
- One Chainlit chat session == one `thread_id`.
- `thread_id` stored in `cl.user_session` at chat start.
- All messages in same session pass same `thread_id` to agent invoke config.
- New session gets a new `thread_id` (natural isolation).
- No persistence across process restart (in-memory only).

### 4.6 Call/loop-limit protection (v2)
Preferred design:
- Use LangChain v1 built-in call-limit middleware in `create_agent(..., middleware=[...])` if available in installed version.
- Configure conservative limits (exact values set in task implementation, e.g., model/tool call caps) to prevent runaway loops.

Fallback design (if middleware unavailable/incompatible):
- enforce a safe recursion/step limit in invoke config (e.g., `recursion_limit`) and/or bounded retry logic
- catch limit-related exceptions and return a friendly "I couldn't finish safely" message

The chosen mechanism must be documented in task verification notes and covered by deterministic tests where possible.

## 5. Configuration & Secrets Plan

### 5.1 `.env` / `.env.example`
- Keep existing placeholders:
  - `MODEL=openai:gpt-4o-mini`
  - `OPENAI_API_KEY=your_api_key_here`
- Add optional v2 guardrail config placeholders only if implemented (examples):
  - `MAX_INPUT_CHARS=500`
  - `MAX_MODEL_CALLS=...` / `MAX_TOOL_CALLS=...` (only if used)
- `.env` remains local-only and git-ignored.

### 5.2 Secret hygiene rules (enforced)
- No hardcoded keys/tokens.
- No secret values in tests, docs, logs, or UI error messages.
- Missing config errors must be actionable but non-sensitive.

## 6. `uv` Environment & Dependency Plan

### 6.1 Environment/setup (uv-only)
All Python workflow commands use `uv`:
- `uv add ...`
- `uv add --dev ...`
- `uv run ...`
- `uv run chainlit run app.py` (v2 UI run command)

No raw global `pip` and no manual venv activation commands.

### 6.2 Planned v2 dependency changes
- Add Chainlit via uv: `uv add chainlit`
- Reuse existing baseline dependencies (`langchain`, `langgraph`, `pydantic`, `python-dotenv`, `pytest`)
- Add only minimal additional packages if strictly required by the installed Chainlit/LangChain integration (document if needed)

## 7. Error & Edge-Case Handling
- **Unknown course/term**: existing tool fallback remains; prompt instructs polite no-guess response.
- **Out-of-domain question**: polite refusal + supported-topics guidance (no hallucination).
- **Empty/whitespace input**: blocked before agent call with friendly message.
- **Overly long input**: blocked before agent call with friendly message.
- **Missing env/model for live run**: clear non-secret message in CLI/UI.
- **API/runtime failure**: friendly UI/CLI-safe message; no traceback shown to end user.
- **Runaway tool/model loop**: call-limit/recursion guard triggers safe stop + friendly message.
- **Streaming unsupported/fails**: fallback to normal response path (non-streaming required).

## 8. Verification Strategy

### 8.1 Per-task verification (required)
Each task includes:
- concrete `uv run ...` command(s) or deterministic checks
- expected result
- pass/fail criteria

### 8.2 Test layers (v1 + v2)
1. **Existing deterministic tests (must keep passing)**
   - `tests/test_tools.py`
   - `tests/test_study_plan.py`
   - `tests/test_memory.py`
2. **New deterministic guardrail tests (v2)**
   - `tests/test_guardrails.py` for input validation (empty/whitespace/too long) and safe error mapping
   - prompt/agent guardrail behavior tests using fake/mock model where feasible (no live API)
3. **Manual smoke checks (`uv run`)**
   - CLI: `uv run python main.py` (when env configured) still works
   - UI: `uv run chainlit run app.py` opens browser chat
   - UI session memory: same session follow-up remembers context; new session does not
   - guardrails: empty input, overly long input, out-of-domain question, unknown course/term -> polite safe responses
4. **Regression check**
   - `uv run pytest -v`
   - `uv run python -m compileall src main.py app.py` (after Task 11+ creates `app.py`)

### 8.3 Minimum acceptance checks mapped to spec
- AC-1..AC-13: existing v1 checks/tests + preserved CLI behavior
- AC-14/15: Chainlit run/import/manual smoke
- AC-16/17: session `thread_id` mapping/manual smoke + deterministic helper tests where possible
- AC-18/19/20: guardrail tests + manual UI smoke
- AC-21: full pytest regression + `main.py` smoke

## 9. Task-by-Task Implementation Strategy
- Follow `specs/task.md` in order (continue with Task 11+ for v2).
- One task at a time: implement -> verify -> mark done.
- Preserve v1 behavior while adding v2.
- Prefer deterministic tests/mocks for guardrails and memory behavior.
- If Chainlit/LangChain version APIs differ, adapt within scope and document exact verified usage.

## 10. Risks & Mitigations
- **Chainlit API differences / streaming complexity**: mitigate by making non-streaming path the baseline and treating streaming as optional.
- **Guardrail overblocking**: mitigate with narrow validation (empty/whitespace/length only) and explicit domain rules; test common valid prompts.
- **Call-limit middleware availability differences**: mitigate with fallback to safe invoke limits/error handling.
- **Regression risk to v1 CLI/tests**: mitigate by running full pytest after each v2 task and keeping `main.py` smoke check.
- **Live API dependency for UI smoke**: mitigate with deterministic unit tests and graceful missing-config handling.

## 11. Deliverable of This Plan
This plan defines the v2 architecture, module boundaries, Chainlit integration, guardrail strategy, `uv` workflow, and verification approach that `specs/task.md` will break into atomic implementation tasks.
