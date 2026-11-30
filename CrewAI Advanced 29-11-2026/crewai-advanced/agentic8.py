from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()

courses = {
    "java": {
        "price": 3999,
        "duration": "90 days"
    },
    "python": {
        "price": 2999,
        "duration": "60 days"
    },
    "devops": {
        "price": 4999,
        "duration": "120 days"
    },
    "agentic ai": {
        "price": 5999,
        "duration": "90 days"
    }
}

@tool("Get Course Price")
def get_course_price(course_name: str) -> str:
    """Returns the price of a particular course."""

    course = courses.get(course_name.lower().strip())

    if course is None:
        return "Course not available"

    return f"Course price is INR {course['price']}"

@tool("Get Course Duration")
def get_course_duration(course_name: str) -> str:
    """Returns the duration of a particular course."""

    course = courses.get(course_name.lower().strip())

    if course is None:
        return "Course not available"

    return f"Course duration is {course['duration']}"


@tool("List Available Courses")
def list_courses() -> str:
    """Returns the names of all available courses."""

    return ", ".join(courses.keys())

#Agent

advisor = Agent(
    role="Course Advisor",

    goal="Help students with accurate course information",

    backstory="An experienced online education advisor",

    llm="gpt-4o-mini",

    verbose=True,
    #Register tools
    tools=[get_course_price, get_course_duration, list_courses]
)

#TASK
task = Task(
    description=(
        "Answer the following student question: {question}. "
        "Use the appropriate available tools whenever "
        "course information is required. "
        "Do not invent course information."
    ),

    expected_output="An accurate and helpful response",

    agent=advisor
)
#Crew

crew = Crew(
    agents=[advisor],
    tasks=[task],
    process=Process.sequential,
    verbose=True
)

question = input("Ask your question: ")

result = crew.kickoff(
    inputs={"question": question}
)

print("\n--- FINAL RESPONSE ---")
print(result.raw)

print("\n--- TOKEN USAGE ---")
print(result.token_usage)