# Model Routing

Streamlit app that routes user prompt to best local Ollama model, then generates answer using selected model.

## What this project does

- Pulls local system metadata (OS, CPU, RAM) for routing context.
- Fetches available Ollama models from `http://localhost:11434`.
- Uses routing model (`qwen3:8b` by default) to rank top 3 candidate models.
- Runs final generation with selected model and validates structured output with Pydantic.
- Provides interactive UI for routing-only or route-plus-generate flow.

## Tech stack

- Python 3.12+
- Streamlit
- Pydantic v2
- Requests
- psutil + py-cpuinfo
- Ollama local API

## Project structure

```text
.
├── main.py                           # Streamlit UI
├── config/
│   └── config.py                     # Ollama endpoint + default router model
└── router/
    ├── classes/ollama_classes.py     # Pydantic schemas
    └── utils/ollama.py               # System info, model list, routing, LLM calls
```

## Setup

1. Install Ollama and pull required models.
2. Ensure Ollama is running at `http://localhost:11434`.
3. Create virtual environment and install dependencies.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

## Run

```bash
streamlit run main.py
```

Open shown local URL in browser.

## Configuration

Edit `config/config.py`:

- `BASE_OLLAMA_URL`: Ollama host URL
- `BASE_OLLAMA_MODEL`: model used for routing decision

## Current flow

1. User enters prompt in UI.
2. App requests candidate models from Ollama.
3. Router call returns top 3 models with confidence and reason.
4. Highest-confidence model selected.
5. Optional generation call runs on selected model.
6. Structured response validated and rendered in UI.

## Limitations right now

- Broad exception handling prints errors but no typed error model.
- No automated tests.
- No benchmark/evaluation harness for routing quality.
- No caching or request deduplication.
- Minimal observability (no metrics/traces/log correlation).
- Hard-coded config without environment-based profiles.

## Enhancement roadmap to showcase your skills over AI

Use this order if goal is strong engineering signal in portfolio/interview.

### 1) Reliability + correctness (highest signal)

- Add strict typed error taxonomy for network, schema, model availability, timeout.
- Replace broad `except Exception` with explicit branches and clear user-facing states.
- Add retry strategy with exponential backoff + jitter.
- Add schema guardrails for malformed JSON/content from model.
- Add circuit-breaker behavior when Ollama repeatedly fails.

### 2) Testing depth (huge differentiator)

- Unit tests for routing and generation helpers with mocked Ollama responses.
- Contract tests for Pydantic schema compatibility across model outputs.
- Integration tests against local Ollama instance (tagged/optional).
- Snapshot tests for UI rendering of routed table and error states.
- Coverage threshold in CI (example: `>=85%` for core modules).

### 3) Evaluation and benchmarking (proves judgment)

- Build prompt dataset by task type (coding, reasoning, summarization, math, extraction).
- Add offline evaluator to score:
  - routing accuracy (best model picked or not),
  - cost estimate,
  - latency,
  - answer quality proxy.
- Produce reproducible benchmark report per commit/model version.
- Track regressions and auto-fail CI when quality drops beyond threshold.

### 4) Observability + performance

- Structured JSON logging with request IDs.
- Metrics: p50/p95 latency, timeout rate, schema-fail rate, retry count, model selection distribution.
- Add response caching for repeated prompts/config combinations.
- Profile system info calls and avoid repeated expensive probes per request.

### 5) Architecture + maintainability

- Split router logic into service layer (`routing_service`, `generation_service`, `ollama_client`).
- Introduce dependency injection for clients to simplify testing.
- Add typed settings via environment variables (`pydantic-settings`).
- Add plugin strategy for non-Ollama backends (OpenAI, vLLM, LM Studio) behind common interface.

### 6) Product UX polish

- Let user override routed model manually with one-click comparison mode.
- Show side-by-side outputs from top 2 models for transparency.
- Add streaming token output.
- Save prompt history + routing decisions for later analysis.

### 7) Security + governance

- Add prompt-injection and unsafe-content filters.
- Redact secrets and personal data from logs.
- Add dependency and license scanning in CI.
- Pin dependency versions and maintain lockfile strategy.

### 8) Delivery maturity (senior-level signal)

- Pre-commit hooks (format, lint, import sort, type checks).
- CI pipeline for test/lint/type-check/benchmark smoke.
- Dockerfile + docker-compose for reproducible local run.
- Versioned changelog and release tags.

## Suggested immediate next milestones

1. Add test harness + mocked Ollama client.
2. Add benchmark dataset + evaluator script.
3. Add structured logging + latency metrics.
4. Refactor into service layers with typed settings.

These four milestones alone strongly demonstrate engineering depth beyond prompt-only AI output.
