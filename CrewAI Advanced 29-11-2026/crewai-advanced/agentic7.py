from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()

@tool("Get Course Price")
def get_course_price(course_name: str) -> str:
    """Returns the price of the requested course."""
    # Simulated course prices
    courses = {
        "Python Programming": "$49.99",
        "Data Science": "$79.99",
        "Web Development": "$59.99",
        "Machine Learning": "$89.99",
        "agentic ai": "$99.99",
        "java": "$39.99",
        "javascript": "$29.99",
    }
        # Normalize the input
    course_name = course_name.lower().strip()

    # Retrieve the price
    price = courses.get(course_name)

    # Handle unavailable courses
    if price is None:
        return "Course not available"

    return f"The course price is INR {price}"
#Agent

advisor = Agent(
    role="Course Advisor",

    goal="Provide accurate course pricing information",

    backstory="An employee of an online training company",

    llm="gpt-4o-mini",

    verbose=True,
    #Register tool
    tools=[get_course_price]
)
#TASK
task = Task(
    description=(
        "Find the price of {course_name}. "
        "Use the available tool to retrieve the price. "
        "Do not invent any pricing information."
    ),

    expected_output="Accurate course pricing information",

    agent=advisor
)

#Crew
crew = Crew(
    agents=[advisor],
    tasks=[task],
    process=Process.sequential,
    verbose=True
)

course_name = input("Enter course name: ")

result = crew.kickoff(
    inputs={"course_name": course_name}
)

print("\n--- FINAL RESPONSE ---")
print(result.raw)

