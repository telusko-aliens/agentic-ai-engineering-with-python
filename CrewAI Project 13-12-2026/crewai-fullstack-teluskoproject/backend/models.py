from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    func
)

from pgvector.sqlalchemy import Vector

from database import Base, engine

from config import EMBEDDING_DIMENSION


# =========================================
# TABLE 1: CUSTOMERS
# =========================================

class Customer(Base):

    __tablename__ = "customers"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )


# =========================================
# TABLE 2: ORDERS
# =========================================

class Order(Base):

    __tablename__ = "orders"

    id = Column(
        Integer,
        primary_key=True
    )

    order_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    course_name = Column(String(150))

    amount = Column(Integer)

    purchase_date = Column(
        DateTime(timezone=True),
        nullable=False
    )

    payment_status = Column(
        String(30),
        default="PAID"
    )

    completed = Column(
        Boolean,
        default=False
    )

    refunded = Column(
        Boolean,
        default=False
    )


# =========================================
# TABLE 3: SUPPORT TICKETS
# =========================================

class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(
        Integer,
        primary_key=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=True
    )

    question = Column(Text, nullable=False)

    category = Column(String(50))

    response = Column(Text)

    status = Column(
        String(50),
        default="PENDING"
    )

    refund_amount = Column(
        Integer,
        default=0
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# =========================================
# TABLE 4: KNOWLEDGE DOCUMENTS
# =========================================

class KnowledgeDocument(Base):

    __tablename__ = "knowledge_documents"

    id = Column(
        Integer,
        primary_key=True
    )

    filename = Column(
        String(255),
        nullable=False
    )

    document_hash = Column(
        String(64),
        unique=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# =========================================
# TABLE 5: KNOWLEDGE CHUNKS
# =========================================

class KnowledgeChunk(Base):

    __tablename__ = "knowledge_chunks"

    id = Column(
        Integer,
        primary_key=True
    )

    document_id = Column(

        Integer,

        ForeignKey(
            "knowledge_documents.id",
            ondelete="CASCADE"
        ),

        nullable=False
    )

    chunk_number = Column(Integer)

    content = Column(Text, nullable=False)

    # NEW:
    # Store OpenAI embedding vectors.

    embedding = Column(
        Vector(EMBEDDING_DIMENSION),
        nullable=False
    )


# =========================================
# CREATE ALL DATABASE TABLES
# =========================================

def create_tables():

    Base.metadata.create_all(
        bind=engine
    )

    print("Database tables created successfully")


if __name__ == "__main__":

    create_tables()