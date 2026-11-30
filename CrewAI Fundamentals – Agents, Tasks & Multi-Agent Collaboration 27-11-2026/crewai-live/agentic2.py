from crewai import Agent, Task, Crew, Process

from dotenv import load_dotenv

load_dotenv()


# Agent 1
researcher = Agent(
    role="Researcher",
    goal="Identify useful information about a topic",
    backstory="An experienced technology researcher",
    llm="gpt-4o-mini",
    verbose=True
)

# Agent 2
writer = Agent(
    role="Content Writer",
    goal="Write simple and engaging articles",
    backstory="An experienced technical writer",
    llm="gpt-4o-mini",
    verbose=True
)
# Agent 3
editor = Agent(
    role="Editor",
    goal="Improve the quality of articles",
    backstory="A senior technical editor",
    llm="gpt-4o-mini",
    # allow_delegation=True,
    verbose=True
)

# Task 1
research_task = Task(
    description="Identify key information about {topic}",
    expected_output="Five important findings",
    agent=researcher
)
# research_task2 = Task(
#     description="Identify key information about {topic}",
#     expected_output="Five important findings",
#     agent=writer
# )

# Task 2
writing_task = Task(
    description="Write an article using the research findings",
    expected_output="A beginner-friendly article",
    agent=writer,
    context=[research_task]
)

# Task 3
editing_task = Task(
    description="Review and improve the article",
    expected_output="A polished and reviewed article",
    agent=editor,
    ##agent=[editor,writer] invalid

    context=[writing_task],
    output_file="article.md"
)


##create a team
crew = Crew(
    agents=[researcher],
    tasks=[research_task, writing_task, editing_task],
    process=Process.sequential,
    verbose=True
)

result=crew.kickoff(inputs={"topic": "Agentic AI"})
print("Task Result:", result.raw)
print("Research Task Output:", research_task.output.raw)
print("Writing Task Output:", writing_task.output.raw)
print("Editing Task Output:", editing_task.output.raw)