# 🤖 AI Agent Platform

A **production-ready, multi-tenant AI Agent platform** built with Python, FastAPI, and Clean Architecture. Users can create custom AI agents, upload documents for RAG (Retrieval-Augmented Generation), and chat with their agents.

---

## 🏗️ Architecture

Strict **Clean Architecture** with four layers. Dependencies flow inward only:

```
┌─────────────────────────────────────────────┐
│              API Layer (Interface)           │
│   Routes · Schemas · Middleware · Deps       │
├─────────────────────────────────────────────┤
│           Application Layer (Use Cases)      │
│   UserService · AgentService · ChatService   │
│   SessionService · DocumentService · Stats   │
├─────────────────────────────────────────────┤
│           Domain Layer (Business Logic)      │
│   Entities · Enums · Exceptions · Ports      │
├─────────────────────────────────────────────┤
│         Infrastructure Layer (Adapters)      │
│   Repositories · OpenAI · Milvus · S3        │
│   Config · Database · Logging · Security     │
└─────────────────────────────────────────────┘
```

## ✨ Features

| Feature | Description |
|---------|-------------|
| **User Management** | Registration, JWT login, user settings |
| **Agent Management** | Create/configure AI agents with custom LLM settings |
| **RAG Pipeline** | Upload docs → extract text → chunk → embed → vector store |
| **Chat** | Full RAG: embed query → search vectors → assemble prompt → LLM |
| **Feedback** | Thumbs up/down on AI responses |
| **Dashboard** | Stats aggregation and recent activity feed |

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Framework** | FastAPI (async) |
| **ORM** | SQLModel |
| **Database** | PostgreSQL 15 |
| **Vector DB** | Milvus 2.3+ |
| **LLM** | OpenAI GPT-4o |
| **Embeddings** | SentenceTransformers (all-MiniLM-L6-v2, 384-dim) |
| **Object Storage** | AWS S3 (boto3) |
| **Doc Processing** | LangChain loaders |
| **Auth** | bcrypt + JWT (python-jose) |
| **Migrations** | Alembic (async) |
| **Package Manager** | uv |
| **Containerization** | Docker + Docker Compose |
| **Logging** | structlog (JSON) |
| **Testing** | pytest + pytest-asyncio |

## 📁 Project Structure

```
ai_agent/
├── domain/                 # Pure business logic (no dependencies)
│   ├── entities.py         # Dataclass entities
│   ├── enums.py            # Domain enumerations
│   ├── exceptions.py       # Exception hierarchy
│   └── ports/              # Abstract interfaces (ABCs)
│       ├── repositories.py # Data access contracts
│       ├── llm_provider.py # LLM interface
│       ├── vector_store.py # Vector DB + embedding interfaces
│       ├── object_storage.py
│       └── security.py
├── infrastructure/         # External service implementations
│   ├── config.py           # Pydantic settings (12-factor)
│   ├── database.py         # Async engine + session management
│   ├── logging.py          # structlog with data masking
│   ├── models.py           # 9 SQLModel ORM tables
│   ├── prompt_builder.py   # LLM prompt assembly
│   ├── adapters/           # Port implementations
│   │   ├── openai_adapter.py
│   │   ├── embedding_adapter.py
│   │   ├── milvus_adapter.py
│   │   ├── s3_adapter.py
│   │   └── security_adapter.py
│   └── repositories/       # SQLModel repo implementations
│       ├── user_repo.py
│       ├── agent_repo.py
│       ├── session_repo.py
│       ├── message_repo.py
│       └── document_repo.py
├── application/            # Business use cases
│   ├── user_service.py
│   ├── agent_service.py
│   ├── session_service.py
│   ├── chat_service.py     # ★ Core RAG pipeline
│   ├── document_service.py
│   └── stats_service.py
├── api/                    # FastAPI interface layer
│   ├── middleware.py       # Error handler + request logging
│   ├── deps.py             # Dependency injection wiring
│   ├── schemas/            # Pydantic v2 DTOs
│   └── routes/             # 7 route modules
└── main.py                 # App factory + lifespan
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.12+ (for local development)
- uv package manager

### 1. Clone & Configure

```bash
git clone <repo-url> && cd AI-Agent
cp .env.example .env
# Edit .env with your actual API keys
```

### 2. Start with Docker Compose

```bash
docker compose up -d
```

This starts 7 services:
- **app** — FastAPI server on port 8000
- **db** — PostgreSQL on port 5432
- **pgadmin** — PgAdmin UI on port 5050
- **etcd** — Milvus metadata store
- **minio** — Object storage for Milvus
- **milvus-standalone** — Vector DB on port 19530
- **attu** — Milvus UI on port 3001

### 3. Local Development

```bash
# Install dependencies
uv sync

# Run the server
uv run uvicorn ai_agent.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Database Migrations

```bash
# Generate a new migration
uv run alembic revision --autogenerate -m "initial tables"

# Apply migrations
uv run alembic upgrade head
```

### 5. Run Tests

```bash
uv run pytest tests/ -v
```

## 📡 API Endpoints

All endpoints are prefixed with `/api/v1`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/register` | Register user |
| `POST` | `/login` | Login & get JWT |
| `GET` | `/user?email=...` | Get user by email |
| `GET` | `/llm-providers` | List LLM providers |
| `POST` | `/agents` | Create agent |
| `GET` | `/agents/{user_id}` | List user's agents |
| `GET` | `/agents/{id}/details` | Get agent + settings |
| `PUT` | `/agents/{id}/settings` | Update settings |
| `DELETE` | `/agents/{id}` | Soft-delete agent |
| `POST` | `/session` | Create session |
| `GET` | `/user/{id}/sessions` | List sessions |
| `GET` | `/session/{id}` | Get session + messages |
| `PATCH` | `/session/{id}/status` | Update status |
| `POST` | `/message/send-message` | **Send message (RAG)** |
| `GET` | `/message/{conv_id}` | Get conversation |
| `POST` | `/message/feedback` | Submit feedback |
| `POST` | `/document/upload` | Upload & vectorize |
| `GET` | `/document/user/{id}` | List documents |
| `GET` | `/document/download?id=` | Get download URL |
| `DELETE` | `/document/{id}` | Delete document |
| `GET` | `/stats/{user_id}` | Dashboard stats |
| `GET` | `/recent-activities/{id}` | Activity feed |

**Interactive docs:** http://localhost:8000/docs

## 🔒 Security

- **Passwords:** bcrypt hashed
- **Auth:** JWT tokens (7-day expiry)
- **API Keys:** Fernet encrypted at rest
- **Logs:** Sensitive data auto-masked by structlog
- **File Upload:** Extension whitelist + 16MB size limit
- **SQL:** Parameterized queries (SQLModel/SQLAlchemy)

## 📋 Environment Variables

See [`.env.example`](.env.example) for all configuration options:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `JWT_SECRET_KEY` | JWT signing secret | Required |
| `AWS_ACCESS_KEY` | S3 access key | Required |
| `MILVUS_HOST` | Milvus hostname | `milvus-standalone` |
| `CORS_ORIGINS` | Allowed CORS origins | `localhost` |

## 📄 License

MIT
