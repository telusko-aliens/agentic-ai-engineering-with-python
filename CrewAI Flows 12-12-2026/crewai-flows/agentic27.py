from crewai.flow.flow import (
    Flow,
    start,
    listen,
    router,
    and_,
    or_
)

from typing import Literal

class OrderFlow(Flow):

    @start()
    def receive_order(self):

        print("Order received")

        self.state["order_id"] = "ORD101"


    @listen(receive_order)
    def process_payment(self):

        print("Processing payment")

        self.state["payment"] = "SUCCESS"


    @listen(receive_order)
    def check_inventory(self):

        print("Checking inventory")

        self.state["inventory"] = "AVAILABLE"

    @router(and_(process_payment, check_inventory))
    def decide_order(self) -> Literal["ship", "cancel"]:
        if (
            self.state["payment"] == "SUCCESS"
            and
            self.state["inventory"] == "AVAILABLE"
        ):

            return "ship"

        return "cancel"
    
    @listen("ship")
    def ship_order(self):

        print("Order shipped")

        self.state["status"] = "SHIPPED"

    @listen("cancel")
    def cancel_order(self):

        print("Order cancelled")

        self.state["status"] = "CANCELLED"

    @listen(
        or_(ship_order, cancel_order)
    )
    def finalize_order(self):

        print("Finalizing order")

        print("Status:", self.state["status"])

        return self.state["status"]
    
flow = OrderFlow()

flow.plot("conditional_order_flow")

result = flow.kickoff()

print("\nFinal Result:", result)