import os
import uuid
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
HEADERS = {"ngrok-skip-browser-warning": "true"}
st.set_page_config(page_title="Multi-Agent AI Assistant", page_icon="🤖", layout="wide")
if "session_id" not in st.session_state:
    try:
        r = requests.post(f"{BACKEND_URL}/session/new", timeout=10, headers=HEADERS)
        r.raise_for_status()
        st.session_state.session_id = r.json()["session_id"]
    except requests.RequestException:
        st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
with st.sidebar:
    st.caption(f"Backend: `{BACKEND_URL}`")
    st.header("📄 Data source")
    uploaded = st.file_uploader("Upload a PDF for the agent to read", type=["pdf"])
    if uploaded is not None and st.button("Send to agent"):
        files = {"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}
        try:
            resp = requests.post(
                f"{BACKEND_URL}/upload/{st.session_state.session_id}",
                files=files,
                headers=HEADERS,
                timeout=30,
            )
            if resp.ok:
                st.success(
                    f"Extracted {resp.json()['chars_extracted']} characters from {uploaded.name}"
                )
            else:
                st.error(resp.text)
        except requests.RequestException as e:
            st.error(f"Backend not reachable: {e}")
    st.divider()
    st.header("📊 Live dashboard")
    if st.button("Refresh dashboard"):
        pass
    try:
        log = requests.get(
            f"{BACKEND_URL}/dashboard", timeout=10, headers=HEADERS
        ).json()["log"]
        if log:
            st.dataframe(
                [
                    {"time": e["timestamp"], "agent": e["agent"], "action": e["action"]}
                    for e in reversed(log)
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.caption("No agent actions logged yet.")
    except requests.RequestException:
        st.warning(
            f"Backend not reachable at {BACKEND_URL} — is the notebook server (and ngrok tunnel, if used) still running?"
        )
st.title("🤖 Multi-Agent AI Assistant")
st.caption(
    "Ask a question, point it at your uploaded PDF, a public API/URL, or a public Google Sheet CSV link, or ask it to generate a report — the orchestrator will route the request through the retrieval, summarization, and action agents as needed."
)
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("trace"):
            with st.expander("🔍 Agent trace for this response"):
                for step in m["trace"]:
                    st.markdown(f"**{step['agent']}**")
                    st.json(step, expanded=False)
prompt = st.chat_input("Ask the agent something...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Agents working..."):
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={"session_id": st.session_state.session_id, "message": prompt},
                    timeout=90,
                    headers=HEADERS,
                )
                resp.raise_for_status()
                data = resp.json()
                answer, trace = (data["answer"], data["trace"])
            except requests.RequestException as e:
                answer, trace = (f"⚠️ Could not reach backend: {e}", [])
        st.markdown(answer)
        if trace:
            with st.expander("🔍 Agent trace for this response"):
                for step in trace:
                    st.markdown(f"**{step['agent']}**")
                    st.json(step, expanded=False)
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "trace": trace}
    )
