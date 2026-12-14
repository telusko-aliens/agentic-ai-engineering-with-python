from crewai.flow.flow import Flow, start, listen

from pydantic import BaseModel

from dotenv import load_dotenv

from pathlib import Path

from research_crew import create_research_crew

from writing_crew import create_writing_crew


load_dotenv()

class ContentState(BaseModel):

    topic: str = ""

    research: str = ""

    article: str = ""

class ContentFlow(Flow[ContentState]):

    @start()
    def receive_topic(self):

        self.state.topic = input(
            "Enter topic: "
        )

    @listen(receive_topic)
    def research_topic(self):

        print("\n--- RESEARCH CREW ---")

        research_crew = create_research_crew()
        result = research_crew.kickoff(
            inputs={
                "topic": self.state.topic
            }
        )
        self.state.research = result.raw
        print("Research completed")

    @listen(research_topic)
    def write_article(self):

        print("\n--- WRITING CREW ---")

        writing_crew = create_writing_crew()

        result = writing_crew.kickoff(
            inputs={
                "topic":self.state.topic,
                "research": self.state.research
            }
        )

        self.state.article = result.raw
    
    @listen(write_article)
    def save_article(self):

        Path("article.md").write_text(

            self.state.article,

            encoding="utf-8"
        )

        print("Article saved successfully")

        return self.state.article
    
flow = ContentFlow()

flow.plot("content_flow")

result = flow.kickoff()

print("\n--- FINAL ARTICLE ---")

print(result)