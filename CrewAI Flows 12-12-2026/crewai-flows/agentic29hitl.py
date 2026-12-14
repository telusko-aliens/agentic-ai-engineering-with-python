from crewai.flow.flow import (
    Flow,
    start,
    listen,
    router
)

from typing import Literal


class RefundFlow(Flow):

    @start()
    def create_refund_request(self):

        self.state["customer"] = "Rahul"

        self.state["amount"] = 3999

        self.state["status"] = "PENDING"

        print("Refund request created")

        print("Customer:", self.state["customer"])

        print("Amount:", self.state["amount"])
    
    @router(create_refund_request)
    def request_approval(self) -> Literal["approved", "rejected"]:
        decision = input("Approve refund? (yes/no): ").lower().strip()


        if decision == "yes":

            return "approved"

        return "rejected"

    @listen("approved")
    def execute_refund(self):
        self.state["status"] = "REFUND_SIMULATED"

        print("Refund simulated successfully")

        return self.state["status"]

    @listen("rejected")
    def cancel_refund(self):

        self.state["status"] = "REJECTED"

        print("Refund cancelled")

        return self.state["status"]



flow = RefundFlow()

result = flow.kickoff()

print("\nFinal Status:", result)

