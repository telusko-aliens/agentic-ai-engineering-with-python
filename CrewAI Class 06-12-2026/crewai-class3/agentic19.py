from crewai import Agent, Task, Crew, Process

from crewai.knowledge.source.text_file_knowledge_source import (
    TextFileKnowledgeSource
)

from dotenv import load_dotenv

load_dotenv()

#embedding
embedding_config = {

    "provider": "openai",

    "config": {

        "model": "text-embedding-3-small"
    }
}

knowledge_source = TextFileKnowledgeSource(

    file_paths=["company_policy.txt"],
    chunk_size=300,
    chunk_overlap=50,
)

#AGENT 

assistant = Agent(
    role="Company Policy Assistant",

    goal="Answer questions using company policies",

    backstory="An experienced policy specialist",

    # Chat model
    llm="gpt-4o-mini",

    verbose=True
)

#TASK 
task = Task(
    description=(
        "Answer the question: {question}. "
        "Use relevant company policy knowledge. "
        "Do not invent policies."
    ),

    expected_output="An accurate policy-based answer",

    agent=assistant
)


#CREW
crew = Crew(
    agents=[assistant],

    tasks=[task],

    process=Process.sequential,

    knowledge_sources=[knowledge_source],

    embedder=embedding_config,

    verbose=True
)


question = input("Enter your question: ")

result = crew.kickoff(
    inputs={"question": question}
)

print("\n--- FINAL ANSWER ---")
print(result.raw)