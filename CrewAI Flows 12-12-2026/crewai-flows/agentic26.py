from crewai.flow.flow import (
    Flow,
    start,
    listen,
    router
)

from typing import Literal

class OrderFlow(Flow):

    @start()
    def receive_order(self):
        self.state["product"] = "laptop"
        self.state["payment"] = input(
            "Payment successful? (yes/no): "
        ).lower().strip()

    @router(receive_order)
    def check_payment(self) -> Literal["success", "failed"]:
        if self.state["payment"] == "yes":
            return "success"
        return "failed"
    
    @listen("success")
    def ship_order(self):

        print("Payment successful")

        print("Order shipped")

        self.state["status"] = "SHIPPED"

        return self.state["status"]
    
    @listen("failed")
    def cancel_order(self):

        print("Payment failed")

        print("Order cancelled")

        self.state["status"] = "CANCELLED"

        return self.state["status"]

flow = OrderFlow()

flow.plot("payment_flow")

result = flow.kickoff()

print("\nFinal Status:", result)