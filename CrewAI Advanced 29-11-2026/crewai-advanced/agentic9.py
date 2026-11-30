from crewai import Agent, Task, Crew, Process
from crewai_tools import FileReadTool
from dotenv import load_dotenv

load_dotenv()

#create file reading tool // specify the file path
file_tool = FileReadTool(file_path="company_policy.txt")


#AGENT
hr_agent = Agent(
    role="HR Assistant",

    goal="Answer employee questions using company policies",

    backstory="An experienced human resources assistant",

    llm="gpt-4o-mini",

    verbose=True,
    #Register tool
    tools=[file_tool]
)


#TASK

task = Task(
    description=(
        "Answer the employee question: {question}. "
        "Read the company policy using the available tool. "
        "Answer only using the policy information. "
        "If the information is unavailable, say so."
    ),

    expected_output="An accurate answer based on company policy",

    agent=hr_agent
)

#CREW
crew = Crew(
    agents=[hr_agent],
    tasks=[task],
    process=Process.sequential,
    verbose=True
)

question = input("Enter your HR question: ")

result = crew.kickoff(
    inputs={"question": question}
)

print("\n--- HR RESPONSE ---")
print(result.raw)
