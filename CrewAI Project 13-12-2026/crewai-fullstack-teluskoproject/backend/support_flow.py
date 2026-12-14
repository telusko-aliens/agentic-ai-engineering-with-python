from typing import Literal

from crewai.flow.flow import (
    Flow,
    start,
    listen,
    router,
    or_
)

from schemas import (
    SupportState,
    TicketClassification,
    RefundRecommendation,
    SupportResponse
)

from crews import (
    create_classification_crew,
    create_refund_crew,
    create_technical_crew,
    create_general_crew
)

from refund_service import check_refund_eligibility


class CustomerSupportFlow(Flow[SupportState]):


    # =====================================
    # STEP 1: CLASSIFICATION
    # =====================================

    @start()
    def classify_request(self):

        print("\n--- CLASSIFICATION CREW ---")

        crew = create_classification_crew()

        result = crew.kickoff(

            inputs={
                "question": self.state.question
            }
        )

        classification = (

            result.pydantic

            or TicketClassification.model_validate_json(
                result.raw
            )
        )

        self.state.category = classification.category

        self.state.classification_reason = (
            classification.reason
        )

        print("Category:", self.state.category)


    # =====================================
    # STEP 2: CONDITIONAL ROUTING
    # =====================================

    @router(classify_request)
    def route_request(self) -> Literal[
        "refund",
        "technical",
        "general"
    ]:

        return self.state.category


    # =====================================
    # BRANCH 1: REFUND WORKFLOW
    # =====================================

    @listen("refund")
    def process_refund(self):

        print("\n--- REFUND WORKFLOW ---")


        if self.state.order_id is None:

            self.state.status = "ORDER_REQUIRED"

            self.state.response = (
                "Please select an order."
            )

            return


        # Deterministic business validation.

        eligible, reason, amount = (

            check_refund_eligibility(

                self.state.customer_id,

                self.state.order_id
            )
        )


        if not eligible:

            self.state.status = "REFUND_NOT_ELIGIBLE"

            self.state.response = reason

            return


        # AI evaluates eligible request.

        crew = create_refund_crew(

            self.state.customer_id,

            self.state.order_id
        )


        result = crew.kickoff(

            inputs={

                "question": self.state.question,

                "verified_amount": amount
            }
        )


        recommendation = (

            result.pydantic

            or RefundRecommendation.model_validate_json(
                result.raw
            )
        )


        # Verify AI recommendation against
        # deterministic business information.

        if (

            not recommendation.eligible

            or recommendation.refund_amount != amount
        ):

            self.state.status = "MANUAL_REVIEW"

            self.state.response = (
                "Refund requires manual verification."
            )

            return


        self.state.refund_amount = amount


        # HUMAN-IN-THE-LOOP:
        # Do not block using input().
        # Return the pending approval status.

        self.state.status = "AWAITING_APPROVAL"

        self.state.response = (

            recommendation.reason +

            "\n\nAwaiting administrator approval."
        )


    # =====================================
    # BRANCH 2: TECHNICAL SUPPORT
    # =====================================

    @listen("technical")
    def process_technical(self):

        print("\n--- TECHNICAL CREW ---")

        crew = create_technical_crew()

        result = crew.kickoff(

            inputs={
                "question": self.state.question
            }
        )


        response = (

            result.pydantic

            or SupportResponse.model_validate_json(
                result.raw
            )
        )


        self.state.response = response.answer

        self.state.sources = response.sources

        self.state.status = "RESPONSE_PROVIDED"


    # =====================================
    # BRANCH 3: GENERAL SUPPORT
    # =====================================

    @listen("general")
    def process_general(self):

        print("\n--- GENERAL CREW ---")

        crew = create_general_crew()

        result = crew.kickoff(

            inputs={
                "question": self.state.question
            }
        )


        response = (

            result.pydantic

            or SupportResponse.model_validate_json(
                result.raw
            )
        )


        self.state.response = response.answer

        self.state.sources = response.sources

        self.state.status = "RESPONSE_PROVIDED"


    # =====================================
    # FINAL STEP
    # =====================================

    @listen(

        or_(
            process_refund,
            process_technical,
            process_general
        )
    )
    def finalize_response(self):

        print("\n--- FLOW COMPLETED ---")

        print("Category:", self.state.category)

        print("Status:", self.state.status)

        return self.state.model_dump()


# =========================================
# INDEPENDENT FLOW TEST
# =========================================

if __name__ == "__main__":

    flow = CustomerSupportFlow()

    flow.plot("telusko_support_flow")

    result = flow.kickoff(

        inputs={

            "customer_id": 1,

            "customer_name": "Rahul",

            "order_id": 1,

            "question": "I want a refund for my Java course"
        }
    )

    print("\nFINAL RESULT:")

    print(result)