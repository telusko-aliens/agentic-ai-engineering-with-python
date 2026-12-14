from crewai.flow.flow import Flow, start, listen

from pydantic import BaseModel, ConfigDict

class OrderState(BaseModel):

    # Validate field assignments.

    model_config = ConfigDict(
        validate_assignment=True
    )

    product: str = ""

    price: int = 0

    quantity: int = 0

    total: int = 0

    status: str = "PENDING"

class OrderFlow(Flow[OrderState]):
    @start()
    def receive_order(self):

        self.state.product = input("Entter product : ")
        self.state.price = int(
            input("Enter price: ")
        )

        self.state.quantity = int(
            input("Enter quantity: ")
        )
        self.state.status = "RECEIVED"

    @listen(receive_order)
    def calculate_total(self):
        self.state.total = (self.state.price * self.state.quanity)
        from crewai.flow.flow import Flow, start, listen

from pydantic import BaseModel, ConfigDict

class OrderState(BaseModel):

    # Validate field assignments.

    model_config = ConfigDict(
        validate_assignment=True
    )

    product: str = ""

    price: int = 0

    quantity: int = 0

    total: int = 0

    status: str = "PENDING"

class OrderFlow(Flow[OrderState]):
    @start()
    def receive_order(self):

        self.state.product = input("Entter product : ")
        self.state.price = int(
            input("Enter price: ")
        )

        self.state.quantity = int(
            input("Enter quantity: ")
        )
        self.state.status = "RECEIVED"

    @listen(receive_order)
    def calculate_total(self):
        self.state.total = (self.state.price * self.state.quantity)
        self.state.status = "CALCULATED"

    @listen(calculate_total)
    def generate_invoice(self):
            print(" -- INVOICE --")
            self.state.status = "COMPLETED"
            print("\n--- INVOICE ---")

            print("Product:", self.state.product)

            print("Quantity:", self.state.quantity)

            print("Total:", self.state.total)

            print("Status:", self.state.status)

            return self.state.total
    
flow = OrderFlow()

flow.kickoff()


print("\n--- COMPLETE STATE ---")

print(flow.state.model_dump_json(indent=2))
