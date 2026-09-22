# 🤖 AI Research Agent

An AI-powered research service that searches the web, summarises findings with an LLM, and
returns a structured report with sources — delivered through a JWT-authenticated FastAPI
backend, a Celery/Redis task queue, and a React dashboard.

**▶ Live demo: https://ai-research-agent-omega-ten.vercel.app**

![Tech Stack](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.135-green) ![React](https://img.shields.io/badge/React-18-61dafb) ![Groq](https://img.shields.io/badge/LLM-Groq-orange)

---

## 🎯 What it does

A user submits a research query → the request is queued to a background worker → the worker
searches the web, feeds the results to an LLM via Groq, and returns a markdown summary
with source links → the frontend polls for the result and renders it. Every query is stored
against the user's account and browsable from a history panel.

---

## ✨ Features

- 🔍 **Web-backed research** — live DuckDuckGo search feeding an LLM summariser
- ⚡ **Async task queue** — requests are offloaded to Celery workers over Redis, so the API
  stays responsive and multiple users can research concurrently
- 🔐 **JWT authentication** — bcrypt-hashed passwords, bearer-token protected endpoints
- 💬 **Per-user history** — every query and result persisted to PostgreSQL
- 📋 **Sourced reports** — markdown rendered with numbered source notes in the margin
- 🎙️ **Voice input** — dictate a question via the Web Speech API where the browser supports it
- ⌨️ **Command palette** — Ctrl/⌘+K to jump to any past report or start new research
- 🌗 **Light and dark themes** — follows the system setting, no flash on load
- 📱 **Responsive** — a three-column reading layout on desktop, single column on mobile
- ♿ **Keyboard accessible** — visible focus, landmarks, live regions, reduced-motion support

### Also in this repo (standalone, not yet wired into the live request path)

These were built while learning the underlying techniques. They run on their own and are
**not** called by the `/research` endpoint:

- `agent.py` — an autonomous agent with a hand-written ReAct loop (thought → action →
  observation), a tool registry, and a sandboxed calculator
- `rag_production.py` — a RAG pipeline with recursive chunking, persistent ChromaDB storage,
  and similarity-scored retrieval
- `rag.py`, `embeddings.py`, `structured.py`, `chat.py`, `main.py` — smaller focused examples

---

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│         React Frontend          │
│   Auth + Search + History       │
└──────────────┬──────────────────┘
               │ HTTP (JWT bearer)
┌──────────────▼──────────────────┐
│         FastAPI Backend         │
│  /signup /login /research       │
│  /result /history /health       │
└───────┬─────────────────┬───────┘
        │                 │
┌───────▼───────┐  ┌──────▼────────┐
│  PostgreSQL   │  │ Celery + Redis│
│ users/history │  │  background   │
└───────────────┘  └──────┬────────┘
                          │
                   ┌──────▼────────┐
                   │ DDGS + Groq   │
                   │ search + LLM  │
                   └───────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, React Router, TanStack Query, Tailwind CSS v4, Radix UI |
| Frontend (content) | react-markdown + remark-gfm + rehype-sanitize, cmdk, sonner, lucide-react |
| Backend | FastAPI, Python 3.12 |
| Database | PostgreSQL, SQLAlchemy |
| Auth | JWT (python-jose), bcrypt via passlib |
| Task Queue | Celery, Redis |
| AI/LLM | Groq (`openai/gpt-oss-120b` by default, set via `GROQ_MODEL`) |
| Vector DB | ChromaDB |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Web Search | DDGS (DuckDuckGo Search) |
| Testing | pytest |

---

## 📁 Project Structure

```
ai-research-agent/
├── frontend/              # React + Vite dashboard ("Reading Room" UI)
│   ├── AUDIT.md           # Pre-redesign baseline
│   └── src/
│       ├── App.jsx        # Router + providers
│       ├── styles/        # tokens.css, global.css, prose.css
│       ├── api/           # axios client, interceptors, endpoint wrappers
│       ├── hooks/         # auth, task polling, history, speech, theme
│       ├── components/    # layout, composer, report, palette
│       ├── pages/         # login, signup, new, task, saved report, 404
│       └── lib/           # source URLs, date grouping, markdown export
├── api.py                 # FastAPI app and endpoints
├── auth.py                # Password hashing, JWT issue/verify
├── database.py            # SQLAlchemy models and session
├── config.py              # Settings loaded from environment
├── tasks.py               # Celery background tasks
├── agent.py               # Autonomous agent with ReAct loop (standalone)
├── rag_production.py      # RAG pipeline (standalone)
├── embeddings.py          # Vector search (standalone)
├── structured.py          # Structured output with Pydantic (standalone)
├── chat.py                # Multi-turn conversation (standalone)
├── main.py                # First LLM API call (standalone)
├── test_agent.py          # pytest unit tests
├── test_api.py            # Manual end-to-end check
├── .env.example           # Template for required env vars
└── requirements.txt       # Python dependencies
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Redis running locally
- PostgreSQL running locally, with a `research_agent` database
- Groq API key (free at [console.groq.com](https://console.groq.com))

### 1. Clone the repository
```bash
git clone https://github.com/Mohit-Kumar-Thakur/ai-research-agent.git
cd ai-research-agent
```

### 2. Set up the Python environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
```

Then fill in `.env`. Generate a signing key rather than inventing one:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

```
GROQ_API_KEY=your-groq-key
GROQ_MODEL=openai/gpt-oss-120b
SECRET_KEY=the-generated-hex-string
DATABASE_URL=postgresql://postgres:your-password@localhost:5432/research_agent
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=http://localhost:3000
```

> **Model availability:** Groq retires hosted models periodically, and this project
> originally targeted `llama-3.3-70b-versatile`, which is no longer served. The model id is
> configurable through `GROQ_MODEL` for that reason. To see what your key can use:
>
> ```bash
> python -c "import os; from groq import Groq; print(*[m.id for m in Groq(api_key=os.environ['GROQ_API_KEY']).models.list().data], sep='
')"
> ```

> **Note:** earlier commits in this repository contained a hardcoded database password and
> JWT signing key. Both have been revoked and replaced with environment variables. If you
> forked this repo before that change, rotate your own credentials — anything committed to
> git history should be treated as public.

### 4. Start Redis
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
cp .env.example .env     # optional; defaults to http://localhost:8000
npm install
npm run dev
```

### 7. Open the app
Go to [http://localhost:3000](http://localhost:3000), create an account, and run a query.

---

## 🧪 Running Tests

```bash
pytest test_agent.py -v
```

The unit tests mock both the web search and the Groq client, so they run offline with no API
key and no network access:

```
test_agent.py::test_research_task_returns_correct_structure PASSED
test_agent.py::test_research_task_handles_no_results PASSED
test_agent.py::test_query_is_preserved_in_result PASSED
3 passed
```

For a full end-to-end check against a running stack (API + worker + Redis + PostgreSQL):

```bash
python test_api.py
```

It signs up a throwaway user, submits a query, polls until the worker finishes, and prints the
result with its sources.

---

## 🎨 Frontend design

The UI treats a finished report as a set document rather than a chat transcript: the answer
runs in a single measured column of Literata at a 68-character measure, with its sources as
numbered notes in the margin beside it. Interface text is Schibsted Grotesk. Both fonts are
self-hosted, so no request goes to Google Fonts at runtime.

While a task is running, the research log shows only states the backend actually reports —
sent, waiting for a worker, searching and summarising, ready — with an elapsed timer. There is
no invented progress bar, because the worker does not publish stages.

---

## ☁️ Deployment

The app runs on Vercel as two projects: the Vite frontend, and the FastAPI backend as a
Python serverless function. Postgres is a free-tier Neon database.

Vercel has no always-on process, so the Celery worker cannot run there — a queued task would
never be consumed. Rather than fork the codebase, `research.run_research` holds the pipeline
and `RESEARCH_MODE` selects how it is scheduled:

| Mode | Where | Behaviour |
|---|---|---|
| `queue` (default) | local development | `/research` hands off to a Celery worker over Redis |
| `inline` | Vercel | `/research` runs the pipeline in-request and stores the finished row |

The API responses are identical in both modes, so the frontend is unchanged between them. A
live run takes about 7 seconds, well inside the platform's function limit.

Environment variables on the API project: `GROQ_API_KEY`, `GROQ_MODEL`, `SECRET_KEY`,
`DATABASE_URL` (injected by the Neon integration), `RESEARCH_MODE=inline`, and `CORS_ORIGINS`
set to the frontend's origin. The frontend project needs `VITE_API_URL` pointing at the API
deployment, read at build time.

---

## 📌 Design notes

- **Why a task queue?** An LLM summarisation round-trip takes 10–30 seconds. Doing that inside
  the request would hold an HTTP connection open and block the worker pool, so `/research`
  returns a `task_id` immediately and the client polls `/result/{task_id}`.
- **Why match history rows on `task_id`?** An earlier version matched the most recent row with
  the same query text, which silently overwrote the wrong record when a user repeated a query.
  The Celery task id is the only stable key.
- **Why not `eval()` in the calculator tool?** The agent's tool input is LLM-generated. The
  calculator parses the expression to an AST and walks it with an operator whitelist, rejecting
  names, calls, and attribute access, and capping exponents so a short input like `9**9**9`
  cannot pin a worker.

---

## 🔮 Roadmap

- [x] Core RAG pipeline (standalone)
- [x] Autonomous agent with web search (standalone)
- [x] Async task queue
- [x] React dashboard
- [x] User authentication
- [x] Chat history per user
- [ ] Wire the ReAct loop and retrieval into the live `/research` path
- [ ] Alembic migrations
- [ ] Endpoint test coverage
- [ ] Docker deployment
- [ ] Cloud deployment (Render/Railway)

---

## 👨‍💻 Author

**Mohit Kumar Thakur**
- GitHub: [@Mohit-Kumar-Thakur](https://github.com/Mohit-Kumar-Thakur)
- Target: AI/ML Engineer | Backend Engineer

---

## 📄 License

MIT License — see [LICENSE](LICENSE).
