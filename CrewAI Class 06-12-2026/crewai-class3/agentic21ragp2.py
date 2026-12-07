from crewai import Agent, Task, Crew, Process

from crewai.tools import tool

from dotenv import load_dotenv

from agentic21rag import(
    ingest_document,
    search_knowledge
)

load_dotenv()

ingest_document(
    "knowledge/company_policy.txt"
)

@tool("Search Academy Knowledge")
def knowledge_search(question: str) -> str:
    """Searches official academy policies using semantic retrieval."""

    return search_knowledge(
        question,
        top_k=3
    )

#AGENT
assistant = Agent(
    role="Academy Support Assistant",

    goal="Answer questions using official academy knowledge",

    backstory="An experienced customer support specialist",

    llm="gpt-4o-mini",
    tools=[knowledge_search],
    verbose=True
)


#TASK

task = Task(
    description=(
        "Answer the following question: {question}. "
        "Use the knowledge search tool to retrieve "
        "relevant company information. "
        "Answer only using supported information. "
        "If the retrieved content does not answer "
        "the question, say information is unavailable."
    ),

    expected_output="An accurate answer with source information",

    agent=assistant
)
#CREW
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,

    verbose=True
)

while True:

    question = input("\nAsk your question: ")

    if question.lower().strip() == "exit":
        break

    result = crew.kickoff(
        inputs={"question": question}
    )

    print("\n--- FINAL ANSWER ---")

    print(result.raw)