from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from database import SessionLocal

from models import Customer, Order, create_tables


create_tables()


with SessionLocal() as db:

    # =====================================
    # PREVENT DUPLICATE SAMPLE DATA
    # =====================================

    existing = db.scalar(

        select(Customer).where(
            Customer.email == "rahul@example.com"
        )
    )

    if existing:

        print("Sample data already exists")

    else:

        # =================================
        # CREATE SAMPLE CUSTOMERS
        # =================================

        rahul = Customer(
            name="Rahul",
            email="rahul@example.com"
        )

        priya = Customer(
            name="Priya",
            email="priya@example.com"
        )

        arjun = Customer(
            name="Arjun",
            email="arjun@example.com"
        )

        db.add_all([
            rahul,
            priya,
            arjun
        ])

        # Generate customer IDs before
        # creating associated orders.

        db.flush()


        # =================================
        # CREATE SAMPLE ORDERS
        # =================================

        now = datetime.now(timezone.utc)

        orders = [

            Order(
                order_number="ORD101",
                customer_id=rahul.id,
                course_name="Java",
                amount=3999,
                purchase_date=now - timedelta(days=3),
                payment_status="PAID",
                completed=False,
                refunded=False
            ),

            Order(
                order_number="ORD102",
                customer_id=priya.id,
                course_name="Python",
                amount=2999,
                purchase_date=now - timedelta(days=15),
                payment_status="PAID",
                completed=False,
                refunded=False
            ),

            Order(
                order_number="ORD103",
                customer_id=arjun.id,
                course_name="Agentic AI",
                amount=5999,
                purchase_date=now - timedelta(days=4),
                payment_status="PAID",
                completed=True,
                refunded=False
            )

        ]

        db.add_all(orders)

        db.commit()

        print("Sample customers and orders created")