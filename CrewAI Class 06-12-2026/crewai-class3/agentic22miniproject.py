from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from crewai_tools import SerperDevTool
from crewai.tasks.task_output import TaskOutput
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

#LLM configure 
llm = LLM(
    model="gpt-4o-mini",
    temperature=0.2,
    max_tokens=2000
)
courses = {
    "Java": {
        "price": 3999,
        "duration_days": 90
    },
    "Python": {
        "price": 2999,
        "duration_days": 60
    },
    "DevOps": {
        "price": 4999,
        "duration_days": 120
    },
    "Agentic AI with Python": {
        "price": 5999,
        "duration_days": 90
    },
    "Agentic AI with Java": {
        "price": 6999,
        "duration_days": 120
    }
}

@tool("List Available Courses")
def list_courses() -> str:
    """Returns all available courses."""

    return ", ".join(courses.keys())

@tool("Get Course Details")
def get_course_details(course_name: str) -> str:
    """Returns the price and duration of a course."""

    # Search for the course ignoring case
    for name, details in courses.items():

        if name.lower() == course_name.lower().strip():

            return (
                f"Course: {name}, "
                f"Price: INR {details['price']}, "
                f"Duration: {details['duration_days']} days"
            )

    return "Course not available"

#Builtin tool
search_tool = SerperDevTool()

#Structured output
class CourseRecommendation(BaseModel):

    course_name: str
    price: int
    duration_days: int
    reason: str
    learning_roadmap: list[str]
    research_sources: list[str]

#AGENTS

researcher = Agent(

    role="Technology Researcher",

    goal="Research technologies and learning trends",

    backstory=(
        "An experienced researcher who identifies "
        "important technologies and learning opportunities"
    ),

    llm=llm,

    # Only the researcher has internet search.
    tools=[search_tool],

    allow_delegation=False,

    verbose=True
)


advisor = Agent(

    role="Course Advisor",

    goal="Recommend suitable and affordable courses",

    backstory=(
        "An education consultant who recommends "
        "courses using actual course information"
    ),

    llm=llm,

    # Register multiple custom tools.
    tools=[
        list_courses,
        get_course_details
    ],

    allow_delegation=False,

    verbose=True
)


planner = Agent(

    role="Learning Roadmap Planner",

    goal="Create practical step-by-step learning roadmaps",

    backstory=(
        "An experienced software trainer who helps "
        "students learn technologies systematically"
    ),

    llm=llm,

    allow_delegation=False,

    verbose=True
)
manager = Agent(

    role="Education Manager",

    goal=(
        "Coordinate the research, course recommendation "
        "and roadmap planning team"
    ),

    backstory=(
        "A senior education manager who delegates work "
        "to suitable specialists and ensures that "
        "recommendations meet student requirements"
    ),

    llm=llm,

    # Manager must be able to delegate.
    allow_delegation=True,

    max_iter=10,

    verbose=True
)


technology = input("Enter technology to learn: ")

budget = int(input("Enter your budget in INR: "))


# Function to perform output validation / guardrail
def validate_recommendation(
    output: TaskOutput
) -> tuple[bool, str]:

    print("\n--- VALIDATING RECOMMENDATION ---")

    try:

        # Retrieve the structured output.
        recommendation = output.pydantic

        # Fallback if the Pydantic object is unavailable.
        if recommendation is None:

            recommendation = (
                CourseRecommendation.model_validate_json(
                    output.raw
                )
            )

    except Exception:

        return False, "Return valid structured output."


    # RULE 1:
    # Check whether the recommended course exists.

    actual_course = courses.get(
        recommendation.course_name
    )

    if actual_course is None:

        return (
            False,
            "Recommend only a course from the available catalog."
        )


    # RULE 2:
    # Verify that the AI has not invented the price.

    if recommendation.price != actual_course["price"]:

        return (
            False,
            f"The actual price is INR {actual_course['price']}."
        )


    # RULE 3:
    # Check whether the course is within the budget.

    if recommendation.price > budget:

        return (
            False,
            f"Recommend a course within INR {budget}."
        )


    # RULE 4:
    # Verify the actual course duration.

    if (
        recommendation.duration_days
        != actual_course["duration_days"]
    ):

        return (
            False,
            "Use the actual duration from the course catalog."
        )


    # RULE 5:
    # The roadmap must contain at least four steps.

    if len(recommendation.learning_roadmap) < 4:

        return (
            False,
            "Provide at least four learning roadmap steps."
        )


    # All business rules passed.

    print("All validations passed successfully!")

    return True, recommendation.model_dump_json()


#TASKS
research_task = Task(

    description=(
        "Delegate technology research to the "
        "Technology Researcher. "
        "Research {technology} using internet search. "
        "Identify important skills, learning topics "
        "and relevant source URLs."
    ),

    expected_output=(
        "Research findings with important skills "
        "and source URLs"
    )
)

recommendation_task = Task(

    description=(
        "Delegate course selection to the Course Advisor. "
        "Find a suitable available course for {technology} "
        "within a budget of INR {budget}. "
        "Use the course tools to retrieve actual "
        "course prices and durations. "
        "Do not invent course information."
    ),

    expected_output=(
        "A suitable course with its actual "
        "price, duration and recommendation reason"
    ),

    # Use the research findings.
    context=[research_task]
)

roadmap_task = Task(

    description=(
        "Delegate roadmap creation to the "
        "Learning Roadmap Planner. "
        "Using the research and course recommendation, "
        "create a practical learning roadmap. "
        "Include at least four learning steps. "
        "Preserve the actual course price, duration "
        "and relevant research source URLs."
    ),

    expected_output=(
        "A complete structured course recommendation "
        "with a learning roadmap and research sources"
    ),

    # Receive outputs from both previous tasks.
    context=[
        research_task,
        recommendation_task
    ],

    # Generate structured output.
    output_pydantic=CourseRecommendation,

    # Validate the generated recommendation.
    guardrail=validate_recommendation,

    # Allow correction retries.
    guardrail_max_retries=3,

    # Save the final validated output.
    output_file="recommendation.json"
)


#CREW

crew = Crew(

    # Worker agents only.
    agents=[
        researcher,
        advisor,
        planner
    ],

    tasks=[
        research_task,
        recommendation_task,
        roadmap_task
    ],

    process=Process.hierarchical,

    # Register our custom manager separately.
    manager_agent=manager,

    verbose=True
)


minimum_price = min(
    course["price"] for course in courses.values()
)

if budget < minimum_price:

    print("No courses available within your budget.")

else:

    result = crew.kickoff(

        inputs={
            "technology": technology,
            "budget": budget
        }
    )


    # =====================================
    # 18. DISPLAY STRUCTURED OUTPUT
    # =====================================

    recommendation = result.pydantic

    if recommendation is None:

        recommendation = (
            CourseRecommendation.model_validate_json(
                result.raw
            )
        )

    print("\n--- FINAL RECOMMENDATION ---")

    print("Course:", recommendation.course_name)

    print("Price:", recommendation.price)

    print("Duration:", recommendation.duration_days)

    print("Reason:", recommendation.reason)


    print("\n--- LEARNING ROADMAP ---")

    for index, step in enumerate(
        recommendation.learning_roadmap,
        start=1
    ):

        print(f"{index}. {step}")


    print("\n--- RESEARCH SOURCES ---")

    for source in recommendation.research_sources:

        print(source)


    print("\n--- JSON OUTPUT ---")

    print(recommendation.model_dump_json(indent=2))


    print("\n--- TOKEN USAGE ---")

    print(result.token_usage)
