
from crewai import Agent, Task, Crew, Process

from crewai.knowledge.source.string_knowledge_source import (
    StringKnowledgeSource
)

from dotenv import load_dotenv

load_dotenv()

company_information = """
Telusko Training Academy was established in 2016.

The academy provides Java, Python, DevOps
and Agentic AI courses.

The Java course costs INR 3999.

The Python course costs INR 2999.

The Agentic AI course costs INR 5999.

Students can request a refund within 7 days
of purchasing a course.

Live classes are conducted on weekends.

Students receive lifetime access to recorded
course videos.
"""

# create knowledge source
knowledge_source = StringKnowledgeSource(
   
    content=company_information
)
#AGENT

advisor = Agent(
    role="Academy Support Assistant",

    goal="Answer questions about Telusko Training Academy",

    backstory=(
        "A customer support assistant who uses "
        "official academy information"
    ),

    llm="gpt-4o-mini",

    verbose=True
)

#TASK
task = Task(
    description=(
        "Answer the following question: {question}. "
        "Use only the provided academy knowledge. "
        "If the answer is unavailable, say so."
    ),

    expected_output="An accurate academy-related answer",

    agent=advisor
)


#CREW
crew = Crew(
    agents=[advisor],

    tasks=[task],

    process=Process.sequential,

    knowledge_sources=[knowledge_source], # register knowledge source with crew 

    verbose=True
)
question = input("Ask your question: ")

result = crew.kickoff(
    inputs={"question": question}
)

#CrewAI handles the knowledge ingestion and retieval process internally
print("\n--- ACADEMY RESPONSE ---")
print(result.raw)