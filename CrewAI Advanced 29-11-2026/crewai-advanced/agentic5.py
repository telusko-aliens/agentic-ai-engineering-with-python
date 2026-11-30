from crewai import Agent, Task, Crew, Process, LLM
from dotenv import load_dotenv

load_dotenv()

llm = LLM(
    model="gpt-4o-mini",
    temperature=0.2,
    max_tokens=500
)
teacher = Agent(
    role="AI Teacher",
    goal="Explain technical concepts simply",
    backstory="An experienced programming instructor",
    llm=llm,
    verbose=True,
    max_iter=3,
    max_rpm=10,
    max_execution_time=60,
    allow_delegation=False
)

task = Task(
    description="Explain {topic} to a beginner",
    expected_output="A short explanation with one example",
    agent=teacher
)
crew = Crew(
    agents=[teacher],
    tasks=[task],
    process=Process.sequential,
    verbose=True
)
topic = input("Enter a topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)
print("\n--- FINAL OUTPUT ---")
print(result.raw)
print("\n--- TOKEN USAGE---")
print(result.token_usage)


