from crewai import Agent, Task, Crew

from dotenv import load_dotenv

load_dotenv()

#Create a AI Employee
teacher = Agent(
    role="AI Teacher",
    goal="Explain technical concepts simply",
    backstory="An experienced teacher who helps beginners",
    llm="gpt-4o-mini",
    verbose=True
)
# Assign a task to the AI Employee
# task = Task(
#     description="Explain Artificial Intelligence",
#     expected_output="A simple explanation with an example",
#     agent=teacher
# )
# assigning task with dynamic input
task = Task(
    description="Explain {topic} to a beginner",
    expected_output="A simple explanation with examples",
    agent=teacher
)

# Create a Crew / team and add the AI Employee to it
crew = Crew(
    agents=[teacher],
    tasks=[task],
    verbose=True
)
# Run the Crew to execute the task
# result=crew.kickoff()
topic = input("Enter a topic: ")

result = crew.kickoff(
    inputs={"topic": topic}
)

print("Task Result:", result.raw)