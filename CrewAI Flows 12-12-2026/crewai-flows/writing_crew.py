from crewai import Agent, Task, Crew, Process

def create_writing_crew():

    writer = Agent(

        role="Technical Writer",

        goal="Write beginner-friendly articles",

        backstory="An experienced technical writer",

        llm="gpt-4o-mini",

        verbose=True
    )
    editor = Agent(

        role="Technical Editor",

        goal="Improve technical articles",

        backstory="A senior technical editor",

        llm="gpt-4o-mini",

        verbose=True
    )
    writing_task = Task(

        description=(
            "Write an article about {topic} "
            "using the following research findings: "
            "{research}"
        ),

        expected_output="A beginner-friendly article",

        agent=writer
    )
    editing_task = Task(

        description=(
            "Review the article and improve "
            "its clarity and readability."
        ),

        expected_output="A polished article",

        agent=editor,

        context=[writing_task]
    )
    crew = Crew(

        agents=[writer, editor],

        tasks=[writing_task, editing_task],

        process=Process.sequential,

        verbose=True
    )
    return crew