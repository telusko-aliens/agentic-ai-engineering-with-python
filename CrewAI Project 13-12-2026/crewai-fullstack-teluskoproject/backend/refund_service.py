from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from database import SessionLocal

from models import Order, Ticket


# =========================================
# 1. DETERMINISTIC REFUND BUSINESS RULES
# =========================================

def evaluate_order(order):

    # Rule 1: Order must exist.

    if order is None:

        return False, "Order not found", 0


    # Rule 2: Payment must be successful.

    if order.payment_status != "PAID":

        return False, "Order is not paid", 0


    # Rule 3: Prevent duplicate refunds.

    if order.refunded:

        return False, "Order already refunded", 0


    # Rule 4: Course must not be completed.

    if order.completed:

        return False, "Course already completed", 0


    # Rule 5: Refund within seven days.

    now = datetime.now(timezone.utc)

    age = now - order.purchase_date

    if age > timedelta(days=7):

        return False, "Refund period has expired", 0


    # Rule 6: Validate refund amount.

    if order.amount is None or order.amount <= 0:

        return False, "Invalid refund amount", 0


    return (
        True,
        "Order is eligible for refund",
        order.amount
    )


# =========================================
# 2. CHECK CUSTOMER REFUND ELIGIBILITY
# =========================================

def check_refund_eligibility(
    customer_id: int,
    order_id: int
):

    with SessionLocal() as db:

        # Verify that the order belongs
        # to the selected customer.

        order = db.scalar(

            select(Order).where(

                Order.id == order_id,

                Order.customer_id == customer_id
            )
        )

        return evaluate_order(order)


# =========================================
# 3. HUMAN-IN-THE-LOOP APPROVAL
# =========================================

def decide_refund(
    ticket_id: int,
    approved: bool
):

    # Start a database transaction.
    # Automatically commit on success.
    # Automatically rollback on exception.

    with SessionLocal.begin() as db:

        # Lock the ticket to prevent
        # simultaneous approval requests.

        ticket = db.scalar(

            select(Ticket)

            .where(Ticket.id == ticket_id)

            .with_for_update()
        )


        if ticket is None:

            raise LookupError("Ticket not found")


        if ticket.status != "AWAITING_APPROVAL":

            raise ValueError(
                "Ticket is not awaiting approval"
            )


        # =================================
        # HUMAN REJECTED THE REFUND
        # =================================

        if not approved:

            ticket.status = "REFUND_REJECTED"

            ticket.response = (
                "Administrator rejected the refund."
            )

            return ticket.status


        # =================================
        # HUMAN APPROVED THE REFUND
        # =================================

        # Lock the associated order.

        order = db.scalar(

            select(Order)

            .where(

                Order.id == ticket.order_id,

                Order.customer_id == ticket.customer_id
            )

            .with_for_update()
        )


        # Revalidate all business rules
        # before executing the refund.

        eligible, reason, amount = evaluate_order(order)


        if not eligible:

            ticket.status = "REFUND_NOT_ELIGIBLE"

            ticket.response = reason

            return ticket.status


        # Verify refund amount.

        if amount != ticket.refund_amount:

            ticket.status = "MANUAL_REVIEW"

            ticket.response = "Refund amount mismatch."

            return ticket.status


        # =================================
        # SIMULATE REFUND EXECUTION
        # =================================

        # No real payment gateway is involved.

        order.refunded = True

        ticket.status = "REFUND_SIMULATED"

        ticket.response = (

            f"Refund of INR {amount} approved "

            "and simulated successfully."
        )

        return ticket.status


# =========================================
# 4. INDEPENDENT TESTING
# =========================================

if __name__ == "__main__":

    print(
        "Rahul:",
        check_refund_eligibility(1, 1)
    )

    print(
        "Priya:",
        check_refund_eligibility(2, 2)
    )

    print(
        "Arjun:",
        check_refund_eligibility(3, 3)
    )