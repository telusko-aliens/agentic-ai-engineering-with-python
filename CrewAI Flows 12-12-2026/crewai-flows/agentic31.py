from crewai.flow.flow import Flow, start

from crewai.flow.persistence import persist

from pydantic import BaseModel

class CounterState(BaseModel):

    counter: int = 0

    customer: str = "Rahul"


@persist()
class CounterFlow(Flow[CounterState]):

    @start()
    def increment_counter(self):

        print("Previous Counter:",self.state.counter)

        self.state.counter += 1

        print( "Current Counter:",self.state.counter)

        print("Customer:", self.state.customer)

        return self.state.counter
    
previous_id = input(

    "Enter previous Flow ID "
    "or press Enter for new Flow: "

).strip()

flow = CounterFlow()

if previous_id:
   result=flow.kickoff(
       inputs={
           "id": previous_id
       }
   )
else:

    result = flow.kickoff()

print("\nFinal Counter:", result)

print("Flow ID:", flow.state.id)