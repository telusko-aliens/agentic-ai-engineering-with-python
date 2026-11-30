from crewai import Agent, Task, Crew, Process
from crewai.tasks.task_output import TaskOutput

from dotenv import load_dotenv

load_dotenv()


# create guardrail function
def validate_word_count(
    output: TaskOutput
) -> tuple[bool, str]:

    # Get the generated text
    content = output.raw

    # Count the number of words
    word_count = len(content.split())

    print("\n--- GUARDRAIL VALIDATION ---")
    print("Generated word count:", word_count)

    # Validate the output
    if word_count > 50:

        print("Validation failed")

        # False means the output is invalid.
        # The second value contains feedback
        # that CrewAI can send to the agent.

        return (
            False,
            f"Your response contains {word_count} words. "
            "Rewrite it using a maximum of 50 words."
        )

    if word_count == 0:

        return (
            False,
            "The response cannot be empty."
        )

    print("Validation successful")

    # True means the output is accepted.
    # Return the validated content.
    return True, content

#AGENT
teacher = Agent(
    role="AI Teacher",
    goal="Explain technical concepts simply",
    backstory="An experienced programming instructor",
    llm="gpt-4o-mini",
    verbose=True
)

#TASK

task = Task(

    description=(
        "Explain {topic} to a beginner "
        "in approximately 150 words."
    ),

    expected_output="A short and simple explanation",

    agent=teacher,
    guardrail=validate_word_count,
    guardrail_max_retries=3
)


#CREW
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


print("\n--- VALIDATED OUTPUT ---")
print(result.raw)

print("Final word count:", len(result.raw.split()))

