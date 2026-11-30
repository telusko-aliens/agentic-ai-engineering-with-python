from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from dotenv import load_dotenv

load_dotenv()
search_tool = SerperDevTool()


#Agent

researcher = Agent(
    role="Technology Researcher",

    goal="Find relevant and up-to-date information",

    backstory="An experienced technology researcher",

    llm="gpt-4o-mini",

    verbose=True,
    tools=[search_tool]
)


writer = Agent(
    role="Technical Writer",

    goal="Convert research into simple explanations",

    backstory="An experienced technical content writer",

    llm="gpt-4o-mini",

    verbose=True
)
#TASK
research_task = Task(
    description=(
        "Search the internet for information about {topic}. "
        "Identify five relevant findings. "
        "Include source URLs from the search results."
    ),

    expected_output="Five research findings with source URLs",

    agent=researcher
)


writing_task = Task(
    description=(
        "Create a beginner-friendly article "
        "using the research findings. "
        "Preserve the relevant source URLs."
    ),

    expected_output="A simple article with source references",

    agent=writer,

    # Reusing yesterday's context concept
    context=[research_task],

    # Save final article to a file
    output_file="research_article.md"
)

#CREW
crew = Crew(
    agents=[researcher, writer],

    tasks=[
        research_task,
        writing_task
    ],

    process=Process.sequential,

    verbose=True
)

topic = input("Enter research topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)

print("\n--- RESEARCH FINDINGS ---")
print(research_task.output.raw)

print("\n--- FINAL ARTICLE ---")
print(result.raw)

print("\n--- TOKEN USAGE ---")
print(result.token_usage)