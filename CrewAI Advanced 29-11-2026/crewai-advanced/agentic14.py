from crewai import Agent, Task, Crew, Process
from crewai.tasks.task_output import TaskOutput
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class CourseRecommendation(BaseModel):

    course_name: str
    price: int
    duration_days: int


def validate_course(
    output: TaskOutput
) -> tuple[bool, str]:

    print("\n--- VALIDATING COURSE ---")

    try:

        # Retrieve the structured Pydantic output
        course = output.pydantic

        # Fallback: attempt to parse raw JSON
        if course is None:
            course = CourseRecommendation.model_validate_json(
                output.raw
            )

    except Exception:

        return (
            False,
            "Generate a valid course recommendation "
            "matching the required structure."
        )


    # BUSINESS RULE 1:
    # Course price must be positive.

    if course.price <= 0:

        return (
            False,
            "Course price must be greater than zero."
        )


    # BUSINESS RULE 2:
    # Maximum course price is INR 10000.

    if course.price > 10000:

        return (
            False,
            "Course price cannot exceed INR 10000."
        )


    # BUSINESS RULE 3:
    # Course duration must be between 1 and 180 days.

    if not 1 <= course.duration_days <= 180:

        return (
            False,
            "Course duration must be between "
            "1 and 180 days."
        )


    # All validations passed
    print("All business validations passed")

    # Return the validated data as JSON.
    return True, course.model_dump_json()


#AGENT

advisor = Agent(

    role="Course Advisor",

    goal="Recommend affordable training courses",

    backstory="An experienced education consultant",

    llm="gpt-4o-mini",

    verbose=True
)

#TASK
task = Task(

    description=(
        "Create a sample course recommendation "
        "for {technology}. "
        "Include the course name, price in INR "
        "and duration in days."
    ),

    expected_output="A structured course recommendation",

    agent=advisor,
    output_pydantic=CourseRecommendation,
    guardrail=validate_course,
    guardrail_max_retries=3
)

#Crew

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


# Retrieve the validated structured output
course = result.pydantic

if course is None:

    course = CourseRecommendation.model_validate_json(
        result.raw
    )
print("\n--- VALIDATED COURSE ---")

print("Course Name:", course.course_name)
print("Price:", course.price)
print("Duration:", course.duration_days)

print("\n--- JSON OUTPUT ---")
print(course.model_dump_json(indent=2))