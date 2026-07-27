# 🤖 Multi-Agent AI Assistant

> A multi-agent AI system with a FastAPI backend and a Streamlit frontend — an LLM orchestrator that routes requests across retrieval, summarization, and action agents, with full observability via Langfuse.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-F55036?style=flat)
![Langfuse](https://img.shields.io/badge/Langfuse-Tracing-blueviolet?style=flat)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat)

---

## 📖 Overview

This project separates a real LLM application into two clean pieces:

- 🧠 **`backend.ipynb`** — a self-contained FastAPI backend (runnable in a Jupyter/Colab kernel) that hosts an **orchestrator agent** powered by Groq. The orchestrator uses tool-calling to decide, per user message, whether to pull in data, summarize it, take an action, or just answer directly.
- 🎨 **`app.py`** — a pure Streamlit UI. It never touches Groq or the agents directly; every action goes through HTTP calls to the backend, keeping the frontend/backend boundary clean.

Point the assistant at an uploaded PDF, a public API/URL, or a public Google Sheet (CSV), and ask it to answer questions, summarize, or generate a report — the orchestrator figures out which agents to call.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧩 **Multi-agent orchestration** | A Groq-powered `OrchestratorAgent` uses tool-calling to route each request to the right specialist agent |
| 📄 **PDF ingestion** | Upload a PDF and the assistant extracts and reasons over its text |
| 🌐 **Web / API retrieval** | Point it at any public URL or JSON API and it fetches the content |
| 📊 **Google Sheet / CSV support** | Reads publicly shared Sheets (as CSV) or any CSV URL |
| ✍️ **Summarization agent** | Dedicated LLM pass for analyzing and condensing retrieved data |
| ⚡ **Action agent** | Generates Markdown reports and simulates sending emails |
| 📈 **Live dashboard** | Every agent action is logged and viewable in the Streamlit sidebar |
| 🔍 **Full tracing** | Langfuse captures every agent span and every underlying Groq call — tokens, latency, cost |
| 🌍 **Deployable anywhere** | Backend runs in Colab + ngrok; frontend runs locally and points at it |

---

## 🏗️ Architecture

```
┌─────────────────┐         HTTP          ┌──────────────────────────┐
│  Streamlit UI    │ ───────────────────▶ │      FastAPI Backend      │
│    (app.py)       │ ◀─────────────────── │     (backend.ipynb)       │
└─────────────────┘                        └──────────────────────────┘
                                                       │
                                          ┌────────────┴────────────┐
                                          │    OrchestratorAgent      │
                                          │   (Groq tool-calling)     │
                                          └────────────┬────────────┘
                                    ┌──────────────────┼──────────────────┐
                                    ▼                  ▼                  ▼
                         ┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐
                         │ DataRetrievalAgent │ │ SummarizationAgent │ │   ActionAgent      │
                         │ PDF / API / CSV    │ │  Groq analysis     │ │ Reports / emails   │
                         └───────────────────┘ └───────────────────┘ └───────────────────┘
                                                       │
                                                       ▼
                                              📊 Langfuse tracing
```

---

## 📂 Repository Structure

```
.
├── app.py             # Streamlit frontend
├── backend.ipynb       # FastAPI backend (notebook edition — run in Jupyter/Colab)
└── README.md
```

---

## 🚀 Getting Started

### 1️⃣ Prerequisites

- Python 3.10+
- A free [Groq API key](https://console.groq.com/keys)
- *(Optional)* A free [Langfuse](https://cloud.langfuse.com) account for tracing
- *(Optional)* An [ngrok](https://dashboard.ngrok.com/get-started/your-authtoken) authtoken, if running the backend on Colab and the frontend locally

### 2️⃣ Run the backend

Open `backend.ipynb` in Jupyter or Google Colab and run the cells top to bottom:

1. Install dependencies
2. Set `GROQ_API_KEY` (via `.env`, Colab Secrets, or directly in the notebook — **never commit a real key**)
3. *(Optional)* Set Langfuse keys for tracing
4. Start the server — it launches FastAPI on a background thread at `http://localhost:8000`
5. *(Optional, Colab only)* Expose it publicly with ngrok if your frontend runs elsewhere

### 3️⃣ Run the frontend

```bash
pip install streamlit requests

# If the backend is on the same machine:
streamlit run app.py

# If the backend is hosted elsewhere (e.g. Colab + ngrok):
BACKEND_URL=https://xxxx-xx-xx.ngrok-free.app streamlit run app.py
```

Then open the local URL Streamlit prints in your browser. 🎉

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/session/new` | Create a new chat session |
| `POST` | `/upload/{session_id}` | Upload a PDF for the agent to read |
| `POST` | `/chat` | Send a message; returns the answer + agent trace |
| `GET` | `/dashboard` | Fetch the live agent action log |
| `GET` | `/report/{filename}` | Download a generated report |

---

## 🔐 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ | Your Groq API key |
| `GROQ_MODEL` | ❌ | Defaults to `openai/gpt-oss-120b` |
| `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` | ❌ | Enables Langfuse tracing |
| `LANGFUSE_BASE_URL` | ❌ | Defaults to the Langfuse cloud (EU) region |
| `NGROK_AUTHTOKEN` | ❌ | Only needed to expose the backend publicly from Colab |
| `BACKEND_URL` | ❌ | Set on the frontend side if the backend isn't on `localhost:8000` |

> ⚠️ **Never commit real keys.** Use a `.env` file (add it to `.gitignore`) or your platform's secrets manager.

---

## 🛠️ Tech Stack

- **LLM**: [Groq](https://groq.com) (`openai/gpt-oss-120b`)
- **Backend**: FastAPI, Uvicorn, Pydantic
- **Frontend**: Streamlit
- **Observability**: Langfuse + OpenInference Groq instrumentation
- **Data handling**: pypdf, pandas, requests

---

## 📌 Notes

- The backend keeps sessions and agent state in memory — restart the kernel to reset everything.
- Free ngrok URLs are ephemeral; you'll get a new one every time the tunnel restarts.
- `llama-3.3-70b-versatile` is deprecated on Groq — this project defaults to `openai/gpt-oss-120b`.

---

## 📄 License

MIT — feel free to use, modify, and build on this.
