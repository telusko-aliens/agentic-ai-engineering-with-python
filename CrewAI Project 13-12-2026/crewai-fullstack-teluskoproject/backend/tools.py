import json

from crewai.tools import tool
from sqlalchemy import select

from database import SessionLocal
from models import Order
from rag_service import search_knowledge


# =========================================
# TOOL 1: ORDER LOOKUP
# =========================================

# Create a tool for a specific customer
# and a specific order.

def create_order_tool(customer_id: int, order_id: int):

    @tool("Get Selected Order Details")
    def get_order_details() -> str:
        """Returns details of the selected customer order."""

        print("\n--- ORDER TOOL EXECUTED ---")

        with SessionLocal() as db:

            order = db.scalar(
                select(Order).where(
                    Order.id == order_id,
                    Order.customer_id == customer_id
                )
            )

            if order is None:
                return "Order not found"

            return json.dumps({
                "order_number": order.order_number,
                "course_name": order.course_name,
                "amount": order.amount,
                "purchase_date": order.purchase_date.isoformat(),
                "payment_status": order.payment_status,
                "completed": order.completed,
                "refunded": order.refunded
            })

    return get_order_details


# =========================================
# TOOL 2: CUSTOM RAG SEARCH
# =========================================

@tool("Search Support Knowledge")
def knowledge_search(question: str) -> str:
    """Searches refund policies, technical guides and course information."""

    print("\n--- KNOWLEDGE TOOL EXECUTED ---")

    results = search_knowledge(
        question,
        top_k=3
    )

    if not results:
        return "No relevant information found."

    return json.dumps(
        results,
        ensure_ascii=False
    )


# =========================================
# INDEPENDENT TOOL TESTING
# =========================================

if __name__ == "__main__":

    print("\nTesting order lookup:")

    order_tool = create_order_tool(
        customer_id=1,
        order_id=1
    )

    print(order_tool.run())

    print("\nTesting knowledge search:")

    print(
        knowledge_search.run(
            question="What is the refund policy?"
        )
    )