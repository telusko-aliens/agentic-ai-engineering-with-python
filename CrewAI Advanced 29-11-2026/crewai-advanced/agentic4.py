from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

load_dotenv()




searcher = Agent(
    role="Researcher",
    goal="Provide useful technical information",
    backstory="An experienced technology researcher",
    llm="gpt-4o-mini",
    verbose=True,
    allow_delegation=False
)

# Agent 2
writer = Agent(
    role="Content Writer",
    goal="Write informative and engaging articles",
    backstory="A writer who collaborates with technical researchers",
    llm="gpt-4o-mini",
    verbose=True,

    # NEW PROPERTY
    allow_delegation=True
)

# only task
writing_task = Task(
    description=(
        "Write a beginner-friendly article about {topic}. "
        "Delegate the technical research to the Researcher "
        "before writing the article."
    ),
    expected_output="An informative article with technical examples",
    agent=writer
)
crew = Crew(
    agents=[writer, searcher],
    tasks=[writing_task],
    process=Process.sequential,
    verbose=True
)

topic = input("Enter a topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)

print(result.raw)