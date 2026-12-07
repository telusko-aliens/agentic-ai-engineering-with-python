from crewai import Agent, Task, Crew, Process

from crewai_tools import PDFSearchTool


from dotenv import load_dotenv

load_dotenv()


# pdf serach tool
pdf_tool = PDFSearchTool(
    pdf="knowledge/student_handbook.pdf"
)

#AGENT

assistant = Agent(
    role="Student Handbook Assistant",

    goal="Find accurate information from the handbook",

    backstory=(
        "An experienced support assistant who "
        "searches official student documents"
    ),

    llm="gpt-4o-mini",
    tools=[pdf_tool],

    verbose=True
)


#TASK

task = Task(
    description=(
        "Answer the student question: {question}. "
        "Use the PDF search tool to retrieve "
        "relevant handbook information. "
        "Do not invent information."
    ),

    expected_output="An answer supported by the handbook",

    agent=assistant
)


#CREW
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,
    verbose=True
)


while True:

    question = input("\nAsk your question: ")

    if question.lower().strip() == "exit":
        break

    result = crew.kickoff(
        inputs={"question": question}
    )

    print("\n--- FINAL ANSWER ---")
    print(result.raw)
