from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

load_dotenv()

#Agent
assistant = Agent(
    role="Personal Learning Assistant",

    goal="Help students with their learning journey",

    backstory=(
        "An experienced assistant who remembers "
        "useful information about students"
    ),

    llm="gpt-4o-mini",

    verbose=True
)

#Task
task = Task(
    description=(
        "Respond to the student's message: {message}. "
        "Use remembered information when relevant. "
        "If you do not know something, say so."
    ),

    expected_output="A helpful and personalized response",

    agent=assistant
)



# Crew and Execution
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,

    memory=True, # enable crewAI memory capabilities

    verbose=True
)

result1 = crew.kickoff(
    inputs={
        "message": (
            "My name is Rahul. "
            "I am a Java developer with 3 years "
            "of experience."
        )
    }
)
print("First Response:", result1.raw)

result2 = crew.kickoff(
    inputs={
        "message": (
            "What is my name and which programming "
            "language do I work with?"
        )
    }
)
print("Second Response:", result2.raw)