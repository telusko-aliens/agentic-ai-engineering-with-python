from crewai import Agent, Task, Crew, Process
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class CourseRecommendation(BaseModel):

    course_name: str
    duration_days: int
    difficulty: str
    topics: list[str]
    reason: str

    #agent
advisor = Agent(
role="Career Advisor",
goal="Recommend suitable learning paths",
backstory="An experienced technology career advisor",
llm="gpt-4o-mini",
verbose=True
)

    #task
task = Task(
    description=(
        "Recommend a beginner-friendly learning path "
        "for {technology}"
    ),

    expected_output="A structured course recommendation",

    agent=advisor,
    output_pydantic=CourseRecommendation

)

    #crew
crew = Crew(
    agents=[advisor],
    tasks=[task],
    process=Process.sequential,
    verbose=True
)
technology = input("Enter technology: ")

result = crew.kickoff(
    inputs={"technology": technology}
)
course = result.pydantic

if course is not None:

    print("\n--- COURSE DETAILS ---")

    # Access individual properties
    print("Course Name:", course.course_name)
    print("Duration:", course.duration_days)
    print("Difficulty:", course.difficulty)
    print("Topics:", course.topics)
    print("Reason:", course.reason)

    # Convert the Python object into JSON
    print("\n--- JSON OUTPUT ---")
    print(course.model_dump_json(indent=2))

else:
    print("Structured output was not available")
    print(result.raw)
