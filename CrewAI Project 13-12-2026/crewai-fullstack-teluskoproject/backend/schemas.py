from pydantic import BaseModel, Field
from typing import Literal


# =========================================
# 1. FASTAPI REQUEST VALIDATION
# =========================================

class TicketRequest(BaseModel):

    customer_id: int = Field(gt=0)

    question: str = Field(
        min_length=3,
        max_length=4000
    )

    order_id: int | None = None


# =========================================
# 2. CLASSIFICATION AGENT STRUCTURED OUTPUT
# =========================================

class TicketClassification(BaseModel):

    category: Literal[
        "refund",
        "technical",
        "general"
    ]

    reason: str


# =========================================
# 3. REFUND AGENT STRUCTURED OUTPUT
# =========================================

class RefundRecommendation(BaseModel):

    eligible: bool

    refund_amount: int = Field(ge=0)

    reason: str


# =========================================
# 4. SUPPORT AGENT STRUCTURED OUTPUT
# =========================================

class SupportResponse(BaseModel):

    answer: str

    sources: list[str] = Field(
        default_factory=list
    )


# =========================================
# 5. CREWAI FLOW SHARED STATE
# =========================================

class SupportState(BaseModel):

    customer_id: int = 0

    customer_name: str = ""

    order_id: int | None = None

    question: str = ""

    category: str = ""

    classification_reason: str = ""

    response: str = ""

    refund_amount: int = 0

    status: str = "PENDING"

    sources: list[str] = Field(
        default_factory=list
    )