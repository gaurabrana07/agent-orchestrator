# 🤖 Multi-Agent AI Workflow Orchestrator

A production-grade multi-agent orchestration system built with **LangGraph**, featuring 6 specialized AI agents, 12 conditional routing edges, semantic caching, model cascading, and a real-time React dashboard.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![React](https://img.shields.io/badge/React-18-61dafb) ![LangGraph](https://img.shields.io/badge/LangGraph-0.2-green) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)

---

## ✨ Features

- **6 Specialized Agent Nodes** — Router, Researcher, Coder, Analyst, Writer, Reviewer
- **12 Conditional Routing Edges** — Dynamic DAG traversal based on query intent
- **LLM Tool Calling** — Tavily web search + sandboxed Python REPL execution
- **Semantic Caching** — Embedding-based similarity cache saving ~3,500 tokens/query
- **Model Cascading** — GPT-3.5 for cheap ops, GPT-4 for complex reasoning (60%+ cost savings)
- **Real-time Graph Visualization** — React Flow animated agent execution graph
- **SSE Streaming** — Server-Sent Events for live node transition updates
- **Metrics Dashboard** — Token usage, cache hit rate, latency tracking

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│              REACT FRONTEND                      │
│  Chat Panel │ Agent Graph (React Flow) │ Metrics │
└──────────────────────┬──────────────────────────┘
                       │ SSE / REST
┌──────────────────────┼──────────────────────────┐
│               FASTAPI BACKEND                    │
│  ┌───────────────────────────────────────────┐  │
│  │         LANGGRAPH STATE MACHINE            │  │
│  │                                             │  │
│  │   Router ──→ Researcher ──→ Analyst        │  │
│  │     │            │             │           │  │
│  │     ├──→ Coder ──┘       ┌────┘           │  │
│  │     │            │       │                 │  │
│  │     └──→ Writer ←────────┘                 │  │
│  │              │                              │  │
│  │         Reviewer ──→ END                    │  │
│  └───────────────────────────────────────────┘  │
│  Semantic Cache │ Model Cascading │ Metrics      │
│  Tools: Tavily Search │ Python REPL │ Calculator │
└──────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- OpenAI API key
- Tavily API key (free at [tavily.com](https://tavily.com))

### Backend Setup
```bash
cd backend
cp .env.example .env        # Add your API keys
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev                  # Opens at http://localhost:5173
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key for GPT-3.5/GPT-4 |
| `TAVILY_API_KEY` | Yes | Tavily search API key |
| `CACHE_ENABLED` | No | Enable semantic caching (default: true) |
| `CACHE_SIMILARITY_THRESHOLD` | No | Cosine similarity threshold (default: 0.92) |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send query, get full response |
| POST | `/api/stream` | Send query, get SSE stream |
| GET | `/api/graph-config` | Node/edge definitions for visualization |
| GET | `/api/metrics` | Token usage, latency, cache stats |
| GET | `/health` | Health check |

---

## 🎯 Agent Nodes

| Node | Role | Model | Tools |
|------|------|-------|-------|
| **Router** | Intent classification & routing | GPT-3.5 | — |
| **Researcher** | Web search & info gathering | GPT-3.5 | Tavily Search |
| **Coder** | Code generation & execution | GPT-4 | Python REPL |
| **Analyst** | Chain-of-thought reasoning | GPT-4 | Calculator |
| **Writer** | Response synthesis & formatting | GPT-3.5 | — |
| **Reviewer** | QA gate with retry logic | GPT-3.5 | — |

---

## 📊 Performance Metrics

| Metric | Value |
|--------|-------|
| Agent nodes | 6 specialized |
| Conditional edges | 12 routing paths |
| Tool round-trip latency | < 1.5s average |
| Token savings (cache) | ~3,500 tokens/hit |
| Cheap model ratio | 60%+ queries on GPT-3.5 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Orchestration | LangGraph |
| LLM Framework | LangChain + OpenAI |
| Backend | FastAPI + Python 3.12 |
| Frontend | React 18 + Vite 5 |
| Styling | Tailwind CSS v4 |
| Graph Viz | React Flow |
| Search | Tavily API |
| Caching | Sentence Transformers (all-MiniLM-L6-v2) |

---

## 📁 Project Structure

```
agent-orchestrator/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings & env vars
│   │   ├── agents/
│   │   │   ├── graph.py         # LangGraph state machine
│   │   │   ├── state.py         # AgentState schema
│   │   │   ├── edges.py         # 12 conditional routing functions
│   │   │   ├── nodes/           # 6 agent implementations
│   │   │   └── tools/           # Tavily, Python REPL, Calculator
│   │   ├── cache/               # Semantic caching
│   │   ├── models/              # Model cascading
│   │   ├── api/                 # Routes & schemas
│   │   └── utils/               # Token tracking, latency
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main layout
│   │   ├── components/          # Chat, AgentGraph, StateViewer
│   │   ├── hooks/               # useChat hook
│   │   └── lib/                 # API client
│   └── package.json
└── README.md
```

---

## 👤 Author

**Gaurab Rana** — [GitHub](https://github.com/gaurabrana07) · [LinkedIn](https://www.linkedin.com/in/gaurab-rana-3569242b8) · [Portfolio](https://www.gaurabrana.me/)

---

## 📄 License

MIT
