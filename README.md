# Local Model Router

An experimental Streamlit app that uses a local Ollama model to rank candidate models for a prompt. You can inspect the routing recommendation, then optionally generate a response with the selected model.

## How it works

1. Reads local system context such as operating system, CPU, and memory.
2. Queries the Ollama API for models available on your machine.
3. Uses a configurable routing model to rank candidates and return a confidence score and reason.
4. Optionally sends the prompt to the selected model and validates the structured response with Pydantic.

This is a local prototype. Routing quality has not yet been benchmarked.

## Requirements

- Python 3.12 or newer
- [Ollama](https://ollama.com/) running at `http://localhost:11434`
- [uv](https://docs.astral.sh/uv/)

## Run locally

```sh
git clone https://github.com/Udbhav-regadamilli/Model-Routing.git
cd Model-Routing
uv sync
ollama pull qwen3:8b
uv run streamlit run main.py
```

Open the local URL printed by Streamlit. Pull any additional models you want to compare with Ollama before using the app.

## Configuration

Edit `config/config.py` to change `BASE_OLLAMA_URL` or `BASE_OLLAMA_MODEL`, the model used to rank candidates.

## Current limitations

- No automated test suite or routing-quality evaluation yet.
- Ollama is the only supported model backend.
- Configuration is currently set in code rather than environment-based profiles.
