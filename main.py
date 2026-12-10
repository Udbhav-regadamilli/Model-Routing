import streamlit as st

from config.config import Config
from router.utils.ollama import (
    get_available_models,
    get_system_details,
    ollama_llm_call,
    ollama_router, openai_llm_call,
)


def _route_prompt(prompt: str, source="ollama", api_key=None):
    routing = ollama_router(prompt, source, api_key=api_key)
    if not routing or not routing.models:
        return None, "Routing failed. Check if Ollama is running and reachable."
    sorted_models = sorted(routing.models, key=lambda x: x.confidence, reverse=True)
    return sorted_models, None


def _generate_answer(prompt: str, provider: str, selected_model: str, api_key: str, temperature: float):
    if provider == "ollama":
        resp = ollama_llm_call(prompt=prompt, model=selected_model, temperature=temperature)
        if not resp:
            return None, "LLM call failed. Check if Ollama is running and model is available."
        return resp, None
    else:
        resp = openai_llm_call(prompt=prompt, model=selected_model, api_key=api_key, temperature=temperature)
        return resp, None


st.set_page_config(page_title="Model Routing Frontend", layout="wide")
st.title("Model Routing Frontend")
st.caption("Interactive frontend using your existing routing + LLM integration.")

with st.sidebar:
    st.header("Connection")
    st.code(Config.BASE_OLLAMA_URL)
    refresh = st.button("Refresh status", width='stretch')

if refresh or "system_details" not in st.session_state:
    st.session_state["system_details"] = get_system_details()
    st.session_state["available_models"] = []
    for provider in Config.AI_PROVIDER_OPTIONS:
        models = get_available_models(provider)
        print(f"Available models: {models}")
        st.session_state["available_models"].extend(models or [])

system_details = st.session_state.get("system_details")
available_models = st.session_state.get("available_models")

left, right = st.columns(2)
with left:
    st.subheader("System Details")
    if system_details:
        st.json(system_details)
    else:
        st.warning("Could not fetch system details from Ollama.")

with right:
    st.subheader("Available Models")
    if available_models:
        st.dataframe(available_models, width='stretch')
    else:
        st.warning("Could not fetch model list from Ollama.")

st.subheader("Prompt")
prompt = st.text_area(
    "Enter your prompt",
    height=180,
    placeholder="Explain recursion with an example in Python.",
)
source_provider = st.selectbox(label="Source", options=["ollama", "openai"])
api_key = ""
if source_provider != "ollama":
    api_key = st.text_input("OpenAI API Key", type="password")
temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.05)

actions_col1, actions_col2 = st.columns(2)
route_clicked = actions_col1.button("Route Prompt", use_container_width=True)
run_clicked = actions_col2.button("Route + Generate", use_container_width=True)


if route_clicked or run_clicked:
    if not prompt.strip():
        st.error("Please enter a prompt.")
    else:
        with st.spinner("Routing prompt..."):
            routed_models, route_error = _route_prompt(prompt.strip(), source_provider, api_key=api_key)

        if route_error:
            st.error(route_error)
        else:
            st.subheader("Top Routed Models")
            st.table(
                [
                    {
                        "model_name": m.model_name,
                        "task_type": m.task_type,
                        "complexity": m.complexity,
                        "confidence": m.confidence,
                        "reason": m.reason,
                    }
                    for m in routed_models
                ]
            )

            selected = routed_models[0]
            st.success(
                f"Selected model: {selected.model_name} "
                f"(confidence: {selected.confidence:.2f})"
            )

            if run_clicked:
                with st.spinner("Generating answer..."):
                    response, answer_error = _generate_answer(
                        prompt=prompt.strip(),
                        provider=source_provider,
                        selected_model=selected.model_name,
                        api_key=api_key,
                        temperature=temperature,
                    )

                if answer_error:
                    st.error(answer_error)
                else:
                    st.subheader("Answer")
                    st.write(response.answer)

                    st.subheader("LLM-reported Best Model")
                    st.json(
                        {
                            "model_name": response.best_model.model_name,
                            "task_type": response.best_model.task_type,
                            "complexity": response.best_model.complexity,
                            "confidence": response.best_model.confidence,
                            "reason": response.best_model.reason,
                        }
                    )
