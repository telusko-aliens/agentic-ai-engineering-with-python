from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

load_dotenv()

#AGENT
#Agent 1
researcher = Agent(
    role="Researcher",
    goal="Gather useful technical information",
    backstory="An experienced technology researcher",
    llm="gpt-4o-mini",
    verbose=True
)

#Agent 2
writer = Agent(
    role="Content Writer",
    goal="Write simple and engaging articles",
    backstory="An experienced technical writer",
    llm="gpt-4o-mini",
    verbose=True
)

#Agent 3
editor = Agent(
    role="Editor",
    goal="Review and improve article quality",
    backstory="A senior technical editor",
    llm="gpt-4o-mini",
    verbose=True
)


# our own custom manager 
manager = Agent(

    role="Technical Project Manager",

    goal=(
        "Coordinate the research, writing and editing "
        "team to deliver high-quality technical content"
    ),

    backstory=(
        "An experienced project manager who identifies "
        "the right employee for each responsibility, "
        "delegates work and reviews results before "
        "approving the final article"
    ),

    llm="gpt-4o-mini",
    allow_delegation=True,
    max_iter=10,
    verbose=True
)


#TASK

research_task = Task(
    description="Identify five useful findings about {topic}",
    expected_output="Five technical research findings"
)


writing_task = Task(
    description=(
        "Write a beginner-friendly article "
        "using the research findings"
    ),

    expected_output="A simple technical article",

    context=[research_task]
)


editing_task = Task(
    description=(
        "Review the article and improve its quality. "
        "Make sure it is understandable for beginners."
    ),

    expected_output="A polished and reviewed article",

    context=[writing_task],

    output_file="managed_article.md"
)
# #CREW
crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, writing_task, editing_task],
    process=Process.hierarchical,
    manager_agent=manager,
    verbose=True
)


topic = input("Enter a topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)


print("\n--- FINAL OUTPUT ---")
print(result.raw)


print("\n--- TOKEN USAGE ---")
print(result.token_usage)