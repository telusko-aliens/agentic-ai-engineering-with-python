# CrewAI Class 06-12-2026

Knowledge sources, RAG and the education advisor mini project with CrewAI.

Class source code for the **Agentic AI Engineering with Python** course.

## Setup

```bash
pip install crewai crewai-tools chromadb openai python-dotenv pydantic
cp .env.example .env    # then add your own keys
```

## Files

- `agentic15.py`, `agentic16.py`, `agentic17.py` — this session's first demos
- `agentic18.py`, `agentic19.py` — knowledge sources from text, PDF and CSV
- `agentic20.py` — PDF knowledge source
- `agentic21rag.py` — RAG with a local Chroma store, built in `chroma_db/`
- `agentic21ragp2.py` — imports from `agentic21rag.py`, so keep both together
- `agentic22miniproject.py` — the education advisor mini project; writes `recommendation.json`

Data used by the scripts:

- `company_policy.txt`, `courses.csv`, `student_handbook.pdf`
- `education_advisor_project_architecture.png` — the mini project's architecture

Run any file on its own:

```bash
python agentic15.py
```
