# CrewAI Advanced 29-11-2026

Tools, delegation, hierarchical crews, guardrails and structured output with CrewAI.

Class source code for the **Agentic AI Engineering with Python** course.
`main.py` and `agentic2.py` to `agentic4.py` come from the 27-11 session and are kept here
so the folder runs on its own.

## Setup

```bash
pip install crewai crewai-tools python-dotenv pydantic
cp .env.example .env    # then add your own keys
```

`agentic10.py` uses `SerperDevTool` for web search, so it also needs a `SERPER_API_KEY`.
`company_policy.txt` is the sample document the `FileReadTool` examples read.

## Files

- `main.py`, `agentic2.py`, `agentic3.py`, `agentic4.py` — from 27-11
- `agentic5.py` to `agentic14.py` — this session
- `company_policy.txt` — input for the file reading examples

Run any file on its own:

```bash
python agentic5.py
```

## Diagrams

The `diagrams/` folder next to this project has the class diagrams, plus an interactive
tool-selection demo you can open in a browser.
