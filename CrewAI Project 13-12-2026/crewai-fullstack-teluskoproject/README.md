# CrewAI Class 13-12-2026 — Telusko Support (full stack)

A CrewAI support assistant with a FastAPI backend, a Postgres + pgvector database
and a React frontend.

Class source code for the **Agentic AI Engineering with Python** course.

## Setup

**1. Start the database**

```bash
docker compose up -d
```

**2. Backend**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
cp ../.env.example .env         # then add your OpenAI key
python seed.py                  # sample data
python ingest.py                # build the vector store from knowledge/
uvicorn main:app --reload
```

**3. Frontend**

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

## Layout

```
backend/
  main.py             FastAPI app and routes
  crews.py            the CrewAI agents and tasks
  support_flow.py     the support flow
  rag_service.py      retrieval over the knowledge files
  refund_service.py   refund rules
  tools.py            tools the agents call
  models.py           database tables
  schemas.py          request and response shapes
  database.py         connection setup
  config.py           settings read from .env
  seed.py             sample data
  ingest.py           loads knowledge/ into the vector store
  knowledge/          course, refund and technical support policies

frontend/             React app built with Vite
database/init.sql     runs once when the Postgres container is created
docker-compose.yml    Postgres with pgvector
```
