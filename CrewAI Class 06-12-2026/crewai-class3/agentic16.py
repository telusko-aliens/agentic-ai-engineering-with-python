
import os
from pathlib import Path
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process


load_dotenv()

#Configuring memory storage location
storage_path = Path(
    "./crewai_memory_demo"
).resolve()

storage_path.mkdir(
    parents=True,
    exist_ok=True
)

os.environ["CREWAI_STORAGE_DIR"] = str(
    storage_path
)

#Agent

assistant = Agent(
    role="Personal Learning Assistant",

    goal="Provide personalized learning assistance",

    backstory=(
        "A learning assistant who uses relevant "
        "remembered student information"
    ),

    llm="gpt-4o-mini",

    verbose=True
)

#Task
task = Task(
    description=(
        "Respond to this message: {message}. "
        "Use relevant memories if available. "
        "Do not invent previous conversations."
    ),

    expected_output="A helpful response",

    agent=assistant
)

#Crew and execution
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,

    memory=True,

    verbose=True
)

print("memory storage path:", storage_path)
print("You can type 'exit' to end the conversation.")

#Continous interaction
while True:

    message = input("\nYou: ")

    if message.lower().strip() == "exit":
        break

    if not message.strip():
        continue

    result = crew.kickoff(
        inputs={"message": message}
    )

    print("\nAssistant:", result.raw)