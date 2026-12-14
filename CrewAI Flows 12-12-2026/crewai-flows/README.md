# CrewAI Flows 12-12-2026

CrewAI Flows: event-driven orchestration with `@start`, `@listen` and `@router`,
unstructured and structured state, parallel branches, flows that drive crews,
human-in-the-loop approval and persistent state.

Class source code for the **Agentic AI Engineering with Python** course.

## Setup

```bash
pip install crewai openai python-dotenv pydantic
cp .env.example .env    # then add your own key
```

Only the scripts that call an LLM need the key — the rest run offline.

## Files

- `agentic23.py` — the first flow: `@start` and `@listen`, passing a return value down the chain
- `agentic24usstate.py` — unstructured state, the `self.state` dictionary
- `agentic25sstate.py` — structured state with a Pydantic `OrderState` model
- `agentic26.py` — `@router` and conditional branching on the payment outcome
- `agentic27.py` — parallel steps joined with `and_()` and `or_()`
- `agentic28.py` — a flow that runs two crews in sequence; writes `article.md`
- `research_crew.py`, `writing_crew.py` — the crews `agentic28.py` imports, so keep all three together
- `agentic29hitl.py` — human-in-the-loop refund approval
- `agentic30hitlfeedback.py` — `@human_feedback` with an LLM classifying the reviewer's reply
- `agentic31.py` — `@persist()`: resume a flow by its ID, state saved to SQLite

Run any file on its own:

```bash
python agentic23.py
```

`flow.plot("name")` writes a `name.html` diagram next to the script. The
generated HTML, `article.md` and the SQLite state file are ignored by git —
they are regenerated on every run.
