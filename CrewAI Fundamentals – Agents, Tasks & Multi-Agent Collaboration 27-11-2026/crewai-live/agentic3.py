from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

load_dotenv()


# agent 1
teacher = Agent(
    role="AI Teacher",
    goal="Help students understand technical concepts",
    backstory="An experienced programming instructor",
    llm="gpt-4o-mini",
    verbose=True
)


# Task 1
explanation_task = Task(
    description="Explain {topic} in simple terms",
    expected_output="A beginner-friendly explanation",
    agent=teacher
)

# Task 2
example_task = Task(
    description="Provide two practical examples",
    expected_output="Two simple practical examples",
    agent=teacher,
    context=[explanation_task]
)

# Task 3
quiz_task = Task(
    description="Prepare five MCQs based on the explanation",
    expected_output="Five MCQs with answers",
    agent=teacher,
    context=[explanation_task, example_task]
)


crew = Crew(
    agents=[teacher],
    tasks=[explanation_task, example_task, quiz_task],
    process=Process.sequential,
    verbose=True    
)
result = crew.kickoff(inputs={"topic": "Artificial Intelligence"})
print("Task Result:", result.raw)