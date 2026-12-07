from crewai import Agent, Task, Crew, Process

from crewai.knowledge.source.text_file_knowledge_source import (
    TextFileKnowledgeSource
)

from crewai.knowledge.source.pdf_knowledge_source import (
    PDFKnowledgeSource
)


from crewai.knowledge.source.csv_knowledge_source import (
    CSVKnowledgeSource
)


from dotenv import load_dotenv

load_dotenv()


#knowledge source text file
text_source = TextFileKnowledgeSource(
    file_paths=["company_policy.txt"]
)

#knowledge source pdf
pdf_source = PDFKnowledgeSource(
    file_paths=["student_handbook.pdf"]
)
#knowledge source csv
csv_source = CSVKnowledgeSource(
    file_paths=["courses.csv"]
)

#Agent

assistant = Agent(
    role="Student Support Assistant",

    goal=(
        "Answer questions using academy policies, "
        "course details and student handbook"
    ),

    backstory="An experienced student support executive",

    llm="gpt-4o-mini",

    verbose=True
)

#Task

task = Task(
    description=(
        "Answer the student question: {question}. "
        "Use the provided knowledge sources. "
        "Do not invent missing information."
    ),

    expected_output="An accurate answer based on academy data",

    agent=assistant
)

#Crew
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,

    knowledge_sources=[text_source, pdf_source, csv_source], # register knowledge sources with crew

    verbose=True
)

while True:

    question = input("\nAsk your question: ")

    if question.lower().strip() == "exit":
        break

    result = crew.kickoff(
        inputs={"question": question}
    )

    print("\nAssistant:", result.raw)