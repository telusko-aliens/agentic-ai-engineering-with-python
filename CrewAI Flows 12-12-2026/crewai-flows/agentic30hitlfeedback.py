from crewai.flow.flow import Flow, start, listen
from crewai.flow.human_feedback import (
    human_feedback,
    HumanFeedbackResult
)

from dotenv import load_dotenv

load_dotenv()

class ContentReviewFlow(Flow):

    @start()
    @human_feedback(message = "Please review this content",
                    emit=[
            "approved",
            "rejected",
            "needs_revision"
        ],
        llm="gpt-4o-mini",

        default_outcome="needs_revision"
                    )
    def generate_content(self):

        return (
            "Agentic AI allows intelligent "
            "applications to use tools, make "
            "decisions and perform tasks."
        )
    
    @listen("approved")
    def publish_content(
        self,
        result: HumanFeedbackResult
    ):

        print("Content approved")

        print("Feedback:", result.feedback)

        print("Publishing simulated")

        return "APPROVED"
    
       
    @listen("rejected")
    def reject_content(
        self,
        result: HumanFeedbackResult
    ):

        print("Content rejected")

        print("Feedback:", result.feedback)

        return "REJECTED"
    
    @listen("needs_revision")
    def revise_content(
        self,
        result: HumanFeedbackResult
    ):

        print("Revision required")

        print("Feedback:", result.feedback)

        return "REVISION_REQUIRED"

flow = ContentReviewFlow()

flow.kickoff()