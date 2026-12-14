from pathlib import Path

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File
)

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select, text, func

from sqlalchemy.orm import Session

from database import engine, get_db

from models import (
    Customer,
    Order,
    Ticket,
    KnowledgeDocument,
    create_tables
)

from schemas import TicketRequest

from support_flow import CustomerSupportFlow

from refund_service import decide_refund

from rag_service import (
    ingest_document,
    search_knowledge
)

from config import FRONTEND_URL


# =========================================
# FASTAPI CONFIGURATION
# =========================================

app = FastAPI(

    title="TeluskoSupport AI",

    version="1.0.0"
)


app.add_middleware(

    CORSMiddleware,

    allow_origins=[FRONTEND_URL],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


create_tables()


# =========================================
# HEALTH CHECK
# =========================================

@app.get("/health")
def health():

    with engine.connect() as connection:

        connection.execute(text("SELECT 1"))

    return {

        "status": "UP",

        "database": "CONNECTED"
    }


# =========================================
# CUSTOMER API
# =========================================

@app.get("/api/customers")
def get_customers(db: Session = Depends(get_db)):

    return db.scalars(

        select(Customer).order_by(Customer.id)

    ).all()


# =========================================
# CUSTOMER ORDERS API
# =========================================

@app.get("/api/orders/{customer_id}")
def get_orders(
    customer_id: int,
    db: Session = Depends(get_db)
):

    return db.scalars(

        select(Order).where(

            Order.customer_id == customer_id
        )

    ).all()


# =========================================
# CREATE SUPPORT TICKET
# =========================================

@app.post("/api/tickets")
def create_ticket(

    request: TicketRequest,

    db: Session = Depends(get_db)
):

    customer = db.get(
        Customer,
        request.customer_id
    )


    if customer is None:

        raise HTTPException(404, "Customer not found")


    # Verify selected order belongs to customer.

    if request.order_id is not None:

        order = db.scalar(

            select(Order).where(

                Order.id == request.order_id,

                Order.customer_id == request.customer_id
            )
        )

        if order is None:

            raise HTTPException(400, "Invalid customer order")


    customer_name = customer.name


    # Create the initial ticket.

    ticket = Ticket(

        customer_id=request.customer_id,

        order_id=request.order_id,

        question=request.question,

        status="PROCESSING"
    )


    db.add(ticket)

    db.flush()

    ticket_id = ticket.id

    db.commit()


    try:

        # New Flow instance for every request.

        flow = CustomerSupportFlow()


        # Execute Agentic AI workflow.

        flow.kickoff(

            inputs={

                "customer_id": request.customer_id,

                "customer_name": customer_name,

                "order_id": request.order_id,

                "question": request.question
            }
        )


        # Ensure workflow reached an expected outcome.

        if flow.state.status in ("PENDING", "PROCESSING"):

            raise RuntimeError("Flow did not complete")


        # Persist the workflow result.

        ticket = db.get(Ticket, ticket_id)

        ticket.category = flow.state.category

        ticket.response = flow.state.response

        ticket.status = flow.state.status

        ticket.refund_amount = flow.state.refund_amount


        if flow.state.sources:

            ticket.response += (

                "\n\nSources reported by AI: "

                + ", ".join(flow.state.sources)
            )


        db.commit()

        db.refresh(ticket)

        return ticket


    except Exception as error:

        print("AI processing error:", error)

        db.rollback()

        ticket = db.get(Ticket, ticket_id)

        ticket.status = "FAILED"

        ticket.response = "AI processing failed."

        db.commit()


        raise HTTPException(

            502,

            f"AI processing failed for ticket {ticket_id}"
        )


# =========================================
# GET TICKETS
# =========================================

@app.get("/api/tickets")
def get_tickets(

    customer_id: int | None = None,

    db: Session = Depends(get_db)
):

    statement = select(Ticket)


    if customer_id is not None:

        statement = statement.where(

            Ticket.customer_id == customer_id
        )


    return db.scalars(

        statement.order_by(Ticket.id.desc())

    ).all()


# =========================================
# GET SINGLE TICKET
# =========================================

@app.get("/api/tickets/{ticket_id}")
def get_ticket(

    ticket_id: int,

    db: Session = Depends(get_db)
):

    ticket = db.get(Ticket, ticket_id)

    if ticket is None:

        raise HTTPException(404, "Ticket not found")

    return ticket


# =========================================
# GET PENDING ADMIN APPROVALS
# =========================================

@app.get("/api/admin/approvals")
def get_approvals(db: Session = Depends(get_db)):

    return db.scalars(

        select(Ticket).where(

            Ticket.status == "AWAITING_APPROVAL"
        )

    ).all()


# =========================================
# APPROVE REFUND
# =========================================

@app.post("/api/admin/tickets/{ticket_id}/approve")
def approve_refund(ticket_id: int):

    try:

        status = decide_refund(ticket_id, True)

        return {"status": status}

    except LookupError as error:

        raise HTTPException(404, str(error))

    except ValueError as error:

        raise HTTPException(409, str(error))


# =========================================
# REJECT REFUND
# =========================================

@app.post("/api/admin/tickets/{ticket_id}/reject")
def reject_refund(ticket_id: int):

    try:

        status = decide_refund(ticket_id, False)

        return {"status": status}

    except LookupError as error:

        raise HTTPException(404, str(error))

    except ValueError as error:

        raise HTTPException(409, str(error))


# =========================================
# UPLOAD KNOWLEDGE DOCUMENT
# =========================================

@app.post("/api/knowledge/upload")
def upload_document(file: UploadFile = File(...)):

    filename = Path(
        file.filename or "document"
    ).name


    # Restrict document size to 2 MB.

    max_size = 2 * 1024 * 1024

    content = file.file.read(max_size + 1)


    if len(content) > max_size:

        raise HTTPException(
            413,
            "Maximum document size is 2 MB"
        )


    try:

        return ingest_document(filename, content)

    except ValueError as error:

        raise HTTPException(400, str(error))

    except Exception as error:

        print("Ingestion failed:", error)

        raise HTTPException(502, "Document ingestion failed")


# =========================================
# LIST KNOWLEDGE DOCUMENTS
# =========================================

@app.get("/api/knowledge/documents")
def list_documents(db: Session = Depends(get_db)):

    return db.scalars(
        select(KnowledgeDocument)
    ).all()


# =========================================
# DELETE KNOWLEDGE DOCUMENT
# =========================================

@app.delete("/api/knowledge/documents/{document_id}")
def delete_document(

    document_id: int,

    db: Session = Depends(get_db)
):

    document = db.get(
        KnowledgeDocument,
        document_id
    )

    if document is None:

        raise HTTPException(404, "Document not found")


    db.delete(document)

    db.commit()


    return {
        "message": "Document deleted successfully"
    }


# =========================================
# TEST CUSTOM RAG THROUGH API
# =========================================

@app.get("/api/knowledge/search")
def search_documents(question: str):

    return search_knowledge(question)


# =========================================
# DASHBOARD STATISTICS
# =========================================

@app.get("/api/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):

    def count_status(status):

        return db.scalar(

            select(func.count(Ticket.id)).where(

                Ticket.status == status
            )
        )


    return {

        "total": db.scalar(
            select(func.count(Ticket.id))
        ),

        "pending": count_status("AWAITING_APPROVAL"),

        "responses": count_status("RESPONSE_PROVIDED"),

        "refunded": count_status("REFUND_SIMULATED")
    }