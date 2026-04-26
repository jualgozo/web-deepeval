<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue" alt="version">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/react-18-61DAFB?logo=react&logoColor=white" alt="react">
  <img src="https://img.shields.io/badge/fastapi-0.110%2B-009688?logo=fastapi&logoColor=white" alt="fastapi">
</p>

<h1 align="center">DeepEval Web</h1>

<p align="center">
  A local-first, single-user dashboard for evaluating Large Language Models.<br>
  A user-friendly interface for the <a href="https://deepeval.com">DeepEval</a> framework.
</p>

---

## Overview

DeepEval Web provides a browser-based interface for the DeepEval framework, enabling developers to manage LLM configurations, generate synthetic "Golden Set" datasets from local documents, execute comprehensive evaluations (RAG, Safety, Agentic, and more), and visualize historical results — all running locally on your machine without requiring cloud accounts or enterprise subscriptions.

**Key Principles:**

- **Local-First** — All data stays on your machine (SQLite). No cloud, no accounts.
- **Developer-Centric** — Cross-OS support (Windows, macOS, Linux) with one-command setup.
- **Visual-Centric** — Transform CLI outputs into intuitive charts and reports.

---

## Features

- **Configuration Management** — CRUD for LLM providers and API keys (OpenAI, Anthropic, Gemini, Ollama)
- **Dataset Management** — Upload CSV/JSON files and manage evaluation datasets
- **Golden Set Generation** — Auto-generate QA pairs from PDF, MD, DOCX, TXT, and CSV documents using LLMs
- **Evaluation Engine** — Run 50+ DeepEval metrics (Faithfulness, AnswerRelevancy, Hallucination, Toxicity, Bias, and more) as background tasks
- **Visualization Dashboard** — Score trend charts, radar charts, and detailed per-test-case results with Recharts
- **Dark Mode** — Default dark theme with light mode toggle
- **Internationalization** — English and Spanish UI (toggle in sidebar)
- **Background Processing** — Evaluations run asynchronously so the UI stays responsive

---

## Architecture

```mermaid
graph TD
    subgraph Client [Frontend — React / Vite]
        UI[Shadcn UI Components]
        RQ[React Query State]
        Charts[Recharts Visualizations]
        I18n[i18next EN/ES]
    end

    subgraph Server [Backend — FastAPI]
        API[REST API Endpoints]
        BT[Background Task Manager]
        Parse[Document Parser]
        DE[DeepEval Engine]
        ORM[SQLAlchemy ORM]
    end

    subgraph Storage [Persistence]
        DB[(SQLite — data.db)]
        Files[Local Uploads]
    end

    subgraph External [LLM Providers]
        OpenAI[OpenAI API]
        Anthropic[Anthropic API]
        Gemini[Google Gemini]
        Ollama[Ollama Local]
    end

    UI <--> API
    API <--> BT
    BT --> DE
    BT --> Parse
    DE <--> OpenAI
    DE <--> Anthropic
    DE <--> Gemini
    DE <--> Ollama
    API <--> ORM
    ORM <--> DB
    Parse <--> Files
    RQ <--> API
    Charts <--> RQ
```

---

## Tech Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Runtime** | Python | 3.10+ | Backend runtime |
| **API** | FastAPI | 0.110+ | Async REST framework with auto-docs |
| **ORM** | SQLAlchemy | 2.0+ | Database models and queries |
| **Database** | SQLite | — | Local single-file database (data.db) |
| **Evaluation** | DeepEval | 0.21+ | LLM evaluation framework (50+ metrics) |
| **Parsing** | Unstructured / PyMuPDF | Latest | Document text extraction |
| **Frontend** | React | 18.x | UI framework |
| **Build** | Vite | 5.x | Dev server and bundler |
| **Styling** | Tailwind CSS | 3.4+ | Utility-first CSS |
| **UI Kit** | Shadcn/ui | — | Accessible component library |
| **Charts** | Recharts | 2.12+ | SVG-based charting |
| **i18n** | i18next | 23+ | Internationalization |
| **State** | React Query | 5.x | Server state management |

---

## Prerequisites

- **Python 3.10** or higher
- **Node.js 18** or higher
- **npm** (comes with Node.js)
- An LLM API key (OpenAI, Anthropic, or Google Gemini) — optional if using Ollama locally

---

## Quick Start

### macOS / Linux

```bash
# 1. Clone the repository
git clone <repository-url>
cd web-deepeval

# 2. Run the setup script
chmod +x scripts/setup.sh
./scripts/setup.sh

# 3. Configure environment (copy the example env file)
cp .env.example .env
# Edit .env with your settings if needed

# 4. Start the backend
source .venv/bin/activate
python -m uvicorn backend.app.main:app --reload

# 5. In a new terminal, start the frontend (for development)
cd frontend
npm run dev
```

### Windows

```bat
:: 1. Clone the repository
git clone <repository-url>
cd web-deepeval

:: 2. Run the setup script
scripts\setup.bat

:: 3. Configure environment
copy .env.example .env

:: 4. Start the backend
.venv\Scripts\activate
python -m uvicorn backend.app.main:app --reload

:: 5. In a new terminal, start the frontend (for development)
cd frontend
npm run dev
```

### Production Mode

The backend serves the pre-built frontend automatically. After running setup, start only the backend:

```bash
source .venv/bin/activate
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Then open **http://127.0.0.1:8000** in your browser.

### Development Mode

Run the backend and frontend separately for hot-reload on both:

| Service | URL | Command |
|---------|-----|---------|
| Backend API | http://localhost:8000 | `uvicorn backend.app.main:app --reload` |
| Frontend Dev | http://localhost:5173 | `cd frontend && npm run dev` |
| API Docs | http://localhost:8000/docs | Automatic (Swagger UI) |

> The frontend dev server proxies `/api` requests to the backend automatically.

---

## Configuration

Environment variables are loaded from a `.env` file in the project root. Copy the example file to get started:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|----------|---------|-------------|
| `PROJECT_NAME` | `DeepEval Web` | Display name for the application |
| `VERSION` | `0.1.0` | Application version |
| `DATABASE_URL` | `sqlite:///data/data.db` | SQLAlchemy database connection string |
| `UPLOAD_DIR` | `data/uploads` | Directory for uploaded files |
| `ALLOWED_ORIGINS` | `["http://localhost:3000", ...]` | CORS allowed origins (JSON list) |

> **Note:** LLM API keys are stored securely in the local SQLite database, not in environment variables. Configure them through the web UI after starting the application.

---

## Project Structure

```
web-deepeval/
├── backend/
│   ├── app/
│   │   ├── api/                    # FastAPI route handlers
│   │   │   ├── configs.py          # LLM configuration CRUD
│   │   │   ├── datasets.py         # Dataset upload and golden generation
│   │   │   └── runs.py             # Evaluation run management
│   │   ├── core/
│   │   │   └── config.py           # Pydantic settings
│   │   ├── models/                 # SQLAlchemy models
│   │   │   ├── llm_config.py       # LLM provider configurations
│   │   │   ├── dataset.py          # Evaluation datasets
│   │   │   ├── run.py              # Evaluation runs
│   │   │   └── golden_generation.py # Golden set generation tracking
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   ├── services/               # Business logic
│   │   │   ├── parser.py           # Document text extraction
│   │   │   ├── golden_gen.py       # Synthetic QA pair generation
│   │   │   └── eval_engine.py      # DeepEval metric execution
│   │   ├── database.py             # SQLAlchemy engine and session
│   │   └── main.py                 # FastAPI application entry point
│   ├── tests/                      # Pytest test suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/             # React components
│   │   │   ├── ui/                 # Shadcn-style UI primitives
│   │   │   ├── layout/             # Sidebar, Header, AppLayout
│   │   │   ├── configs/            # Configuration forms
│   │   │   ├── datasets/           # Upload and golden generation
│   │   │   ├── evaluations/        # Evaluation launcher and run cards
│   │   │   └── dashboard/          # Charts and stats
│   │   ├── hooks/                  # React Query data hooks
│   │   ├── lib/                    # Utilities, API client, i18n
│   │   ├── pages/                  # Route-level page components
│   │   ├── types/                  # TypeScript type definitions
│   │   ├── App.tsx                 # Router and provider setup
│   │   └── main.tsx                # Application entry point
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── package.json
├── scripts/
│   ├── setup.sh                    # macOS/Linux installation
│   └── setup.bat                   # Windows installation
├── data/                           # Local database and uploads (gitignored)
├── .env.example                    # Environment variable template
└── README.md
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| | | |
| `GET` | `/api/configs` | List all LLM configurations |
| `POST` | `/api/configs` | Create a new configuration |
| `GET` | `/api/configs/{id}` | Get a configuration by ID |
| `PUT` | `/api/configs/{id}` | Update a configuration |
| `DELETE` | `/api/configs/{id}` | Delete a configuration |
| | | |
| `GET` | `/api/datasets` | List all datasets |
| `POST` | `/api/datasets/upload` | Upload a CSV/JSON dataset file |
| `POST` | `/api/datasets/generate-golden` | Generate golden set from a document |
| `GET` | `/api/datasets/{id}` | Get a dataset by ID |
| `DELETE` | `/api/datasets/{id}` | Delete a dataset and its file |
| | | |
| `GET` | `/api/runs` | List evaluation runs (with filters) |
| `POST` | `/api/runs` | Create and start a new evaluation run |
| `GET` | `/api/runs/{id}` | Get run details with results |
| `DELETE` | `/api/runs/{id}` | Delete a run |

> Full interactive documentation is available at `http://localhost:8000/docs` when the server is running.

---

## Testing

### Backend Tests

```bash
source .venv/bin/activate

# Run all tests
pytest

# Run with coverage report
pytest --cov=backend --cov-report=term-missing

# Run a specific test file
pytest backend/tests/test_configs.py -v
```

### Frontend Tests

```bash
cd frontend

# Run tests (when configured)
npm test

# Run linting
npm run lint
```

---

## Troubleshooting

### Common Issues

<details>
<summary><strong>Port 8000 already in use</strong></summary>

Another process is using port 8000. Either stop it or use a different port:

```bash
# Find the process on macOS/Linux
lsof -i :8000

# Run on a different port
python -m uvicorn backend.app.main:app --port 8001
```

Remember to update the Vite proxy in `frontend/vite.config.ts` if you change the backend port.
</details>

<details>
<summary><strong>ModuleNotFoundError after activating venv</strong></summary>

Dependencies may not be installed. Re-run the installation:

```bash
source .venv/bin/activate
pip install -r backend/requirements.txt
```
</details>

<details>
<summary><strong>npm: command not found</strong></summary>

Node.js is not installed or not in your PATH. Install it from [nodejs.org](https://nodejs.org/) (v18 or higher recommended).
</details>

<details>
<summary><strong>Frontend shows blank page in production</strong></summary>

Ensure the frontend has been built:

```bash
cd frontend
npm install
npm run build
```

The backend serves static files from `frontend/dist/`. If the directory doesn't exist, the backend will return a 404 for the root URL.
</details>

<details>
<summary><strong>DeepEval evaluation fails with authentication error</strong></summary>

Verify that your LLM API key is correctly configured in the web UI (Configurations page). For Ollama users, ensure the base URL is set correctly (default: `http://localhost:11434`).
</details>

<details>
<summary><strong>Permission denied on setup.sh</strong></summary>

Make the script executable:

```bash
chmod +x scripts/setup.sh
```
</details>

### Known Limitations

| Limitation | Description | Workaround |
|-----------|-------------|------------|
| **No pagination** | All list endpoints return complete result sets | Acceptable for local single-user use with moderate data |
| **No authentication** | No login or user management — local-first design | Run on localhost only; do not expose to the internet |
| **Plaintext API keys** | LLM keys stored unencrypted in SQLite | Acceptable for local single-user deployment |
| **Synchronous golden generation** | Large documents may cause request timeouts | Use smaller documents or increase server timeout |
| **No database migrations** | Schema uses `create_all()` on startup | Drop and recreate `data.db` if schema changes |
| **No run cancellation** | Running evaluations cannot be cancelled via the UI | Restart the server to stop a running evaluation |

---

## Roadmap

- **Phase 3** — Web evaluation with Playwright, PDF/CSV report export, and advanced tracing
- **In Progress** — Alembic database migrations, paginated endpoints, run cancellation
- **Planned** — WebSocket progress streaming, retry failed runs, dataset content preview

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'Add my feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

### Development Setup

```bash
# Backend development
source .venv/bin/activate
pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --reload

# Frontend development (separate terminal)
cd frontend
npm install
npm run dev
```

### Code Style

- **Backend**: Follow PEP 8. Use type hints and Pydantic models for all API boundaries.
- **Frontend**: Follow the existing TypeScript patterns. Use React Query for data fetching and `cn()` for class merging.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.