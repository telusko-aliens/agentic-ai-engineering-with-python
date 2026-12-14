from crewai.flow.flow import Flow, start, listen

class OrderFlow(Flow):

    @start()
    def receive_order(self):
        print("Receiving order")

        self.state["product"] = "Laptop"

        self.state["price"] = 50000

        self.state["quantity"] = 2

    @listen(receive_order)
    def calculate_total(self):
        print("Calculating total")

        price = self.state["price"]

        quanity = self.state["quantity"]

        total = price * quanity

        self.state["total"] = total


    @listen(calculate_total)
    def generate_invoice(self):
        print(" -- INVOICE --")
        print("Product:", self.state["product"])

        print("Quantity:", self.state["quantity"])

        print("Price:", self.state["price"])

        print("Total:", self.state["total"])
        self.state["status"] = "COMPLETED"

        return self.state["total"]

flow = OrderFlow()

flow.kickoff()

print(" Complete state ")
print(flow.state)