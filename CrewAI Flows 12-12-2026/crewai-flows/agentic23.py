from crewai.flow.flow import Flow, start, listen

class OrderFlow(Flow):

    @start()
    def receive_order(self):
        print("Step 1: Receiving order")

        product = "Laptop"

        # Return information to the next method.

        return product

    @listen(receive_order)
    def process_order(self, product):
        print("Step 2: Processing order")

        # product contains the returned value
        # from receive_order.

        print("Product:", product)

        return f"{product} processed successfully"

    @listen(process_order)
    def complete_order(self, result):

        print("Step 3: Completing order")

        print(result)

        return "Order completed successfully"

flow = OrderFlow()

flow.plot("order_flow")

result = flow.kickoff()

print("\nFinal Result:", result)