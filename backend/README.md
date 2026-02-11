# NeuroPilot Backend

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 4. Start PostgreSQL (Docker)
docker run -d --name neuropilot-db \
  -e POSTGRES_DB=neuropilot \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 postgres:16

# 5. Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API

| Method | Path           | Description              |
|--------|----------------|--------------------------|
| POST   | `/api/task`    | Submit a new task        |
| GET    | `/api/task/:id`| Retrieve task by ID      |
| GET    | `/api/tasks`   | List recent tasks        |
| GET    | `/health`      | Health check             |

## Architecture

```
app/
├── main.py               # FastAPI app + lifespan
├── config.py             # Pydantic settings
├── api/routes.py         # Thin HTTP controllers
├── agents/
│   ├── agent_controller  # ReAct loop engine
│   ├── planner           # Pre-execution plan generation
│   ├── tool_registry     # Tool discovery & dispatch
│   ├── llm_provider      # Groq / OpenAI factory
│   └── memory            # PostgreSQL persistence
├── tools/
│   ├── base              # Abstract tool contract
│   ├── search_tool       # Tavily web search
│   ├── python_tool       # Sandboxed code execution
│   └── file_tool         # Workspace file I/O
├── models/schemas.py     # Pydantic DTOs
└── services/
    ├── database          # SQLAlchemy engine
    └── task_service      # Orchestration layer
```
