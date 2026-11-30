from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

load_dotenv()

#AGENTS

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


#TASK
research_task = Task(
    description=(
        "Identify five important findings about {topic}"
    ),
    expected_output="Five useful research findings"
)

writing_task = Task(
    description=(
        "Write a beginner-friendly article "
        "using the research findings"
    ),
    expected_output="A well-structured technical article",
    context=[research_task]
)

editing_task = Task(
    description=(
        "Review the article, correct mistakes "
        "and improve readability"
    ),
    expected_output="A polished technical article",
    context=[writing_task],
    output_file="final_article.txt"
)

#CREW

crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, writing_task, editing_task],
    process=Process.hierarchical,
    manager_llm="gpt-4o-mini",
    verbose=True
)

topic = input("Enter a topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)


print("\n--- FINAL ARTICLE ---")
print(result.raw)


print("\n--- TOKEN USAGE ---")
print(result.token_usage)