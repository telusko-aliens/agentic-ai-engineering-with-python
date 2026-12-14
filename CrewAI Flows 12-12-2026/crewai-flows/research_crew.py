from crewai import Agent, Task, Crew, Process

def create_research_crew():

    researcher = Agent(

        role="Technical Researcher",

        goal="Identify important technical concepts",

        backstory=(
            "An experienced technology researcher"
        ),

        llm="gpt-4o-mini",

        verbose=True
    )
    research_task = Task(

        description=(
            "Identify five important technical "
            "concepts about {topic}. "
            "Explain each concept briefly."
        ),

        expected_output="Five technical findings",

        agent=researcher
    )
    crew = Crew(

        agents=[researcher],

        tasks=[research_task],

        process=Process.sequential,

        verbose=True
    )

    return crew
