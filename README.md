# 🤖 AI Research Agent

An autonomous AI-powered research agent that searches the web, retrieves relevant information using RAG (Retrieval Augmented Generation), and delivers structured summaries via a modern React dashboard.

Built as a learning project to transition from data engineering to AI/ML engineering.

![Tech Stack](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green) ![React](https://img.shields.io/badge/React-18-61dafb) ![Groq](https://img.shields.io/badge/LLM-Groq-orange)

---

## 🎯 What it does

A user types (or speaks) a research query → the agent autonomously searches the web → retrieves and ranks relevant information → summarises findings using an LLM → returns a structured report with sources — all in under 30 seconds.

---

## ✨ Features

- 🔍 **Autonomous web search** — agent searches and retrieves real-time information
- 🧠 **RAG pipeline** — semantic search over documents using vector embeddings
- ⚡ **Async task queue** — multiple users can research simultaneously via Celery + Redis
- 📋 **Structured output** — results formatted in clean markdown with source links
- 🎙️ **Voice input** — speak your research query instead of typing
- 💬 **Chat history** — view and revisit past research sessions
- 🔐 **User authentication** — secure login with JWT tokens
- 📱 **Responsive UI** — clean dark-themed React dashboard

---

## 🏗️ Architecture

┌─────────────────────────────────┐
│         React Frontend          │
│  Voice Input + Search + History │
└──────────────┬──────────────────┘
│ HTTP
┌──────────────▼──────────────────┐
│         FastAPI Backend         │
│  /research  /result  /history   │
└──────────────┬──────────────────┘
│
┌──────────────▼──────────────────┐
│      Celery + Redis             │
│   Background task processing    │
└──────────────┬──────────────────┘
│
┌──────────────▼──────────────────┐
│   Groq LLM + ChromaDB           │
│   RAG Pipeline + Embeddings     │
└─────────────────────────────────┘

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Axios, React Markdown |
| Backend | FastAPI, Python 3.12 |
| Task Queue | Celery, Redis |
| AI/LLM | Groq (Llama 3.3 70B) |
| Vector DB | ChromaDB |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Web Search | DDGS (DuckDuckGo Search) |
| Testing | pytest |

---

## 📁 Project Structure

ai-research-agent/
├── frontend/              # React UI
│   ├── src/
│   │   ├── App.js         # Main component
│   │   └── App.css        # Styling
├── api.py                 # FastAPI backend
├── tasks.py               # Celery background tasks
├── agent.py               # Autonomous agent with ReAct loop
├── rag_production.py      # Production RAG pipeline
├── embeddings.py          # Vector search
├── structured.py          # Structured output with Pydantic
├── chat.py                # Multi-turn conversation
├── main.py                # First LLM API call
├── test_agent.py          # pytest unit tests
├── .env                   # API keys (not committed)
└── requirements.txt       # Python dependencies

---

## 🚀 Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Redis (running locally)
- Groq API key (free at console.groq.com)

### 1. Clone the repository
```bash
git clone https://github.com/Mohit-Kumar-Thakur/ai-research-agent.git
cd ai-research-agent
```

### 2. Set up Python environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in the root directory:

GROQ_API_KEY=your-groq-api-key-here

### 4. Start Redis
Make sure Redis is running on your machine.
```bash
redis-cli ping   # should return PONG
```

### 5. Start the backend services

**Terminal 1 — FastAPI:**
```bash
uvicorn api:app --reload
```

**Terminal 2 — Celery Worker:**
```bash
celery -A tasks worker --loglevel=info --pool=solo
```

### 6. Start the frontend

**Terminal 3:**
```bash
cd frontend
npm install
npm start
```

### 7. Open the app
Go to [http://localhost:3000](http://localhost:3000)

---

## 🧪 Running Tests

```bash
pytest test_agent.py -v
```

Expected output:

test_agent.py::test_research_task_returns_correct_structure PASSED
test_agent.py::test_research_task_handles_no_results PASSED
test_agent.py::test_query_is_preserved_in_result PASSED
3 passed in 2.43s

---

## 📚 What I Learned

This project was built phase by phase as a learning journey:

| Phase | Concepts |
|---|---|
| Phase 1 | LLM APIs, tokens, temperature, prompt engineering |
| Phase 2 | Embeddings, vector databases, semantic search |
| Phase 3 | RAG architecture, chunking, persistent storage |
| Phase 4 | AI agents, ReAct loop, tool use, web search |
| Phase 5 | Async systems, Celery, Redis, pytest |
| Phase 6 | React frontend, FastAPI integration, deployment |

---

## 🔮 Roadmap

- [x] Core RAG pipeline
- [x] Autonomous agent with web search
- [x] Async task queue
- [x] React dashboard
- [ ] Voice input
- [ ] User authentication
- [ ] Chat history per user
- [ ] Docker deployment
- [ ] Cloud deployment (Render/Railway)

---

## 👨‍💻 Author

**Mohit Kumar Thakur**
- GitHub: [@Mohit-Kumar-Thakur](https://github.com/Mohit-Kumar-Thakur)
- Target: AI/ML Engineer | Backend Engineer

---

## 📄 License

MIT License — feel free to use this project as a reference for your own learning.