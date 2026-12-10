
import os
import re
import time
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

llm = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"

MAX_RETRIES = 2


# --------------------------------------------------
# 2. SAMPLE DATA
# --------------------------------------------------

ORDERS = {
    "ORD-101": {
        "item": "Laptop",
        "status": "Delivered"
    },
    "ORD-102": {
        "item": "Mobile Phone",
        "status": "Out for delivery"
    },
    "ORD-103": {
        "item": "Headphones",
        "status": "Processing"
    }
}

FAQS = [
    {
        "keywords": ["return", "refund"],
        "answer": (
            "Customers can request a return within "
            "7 days of receiving an eligible product."
        )
    },
    {
        "keywords": ["payment", "paid", "charged"],
        "answer": (
            "Payments can be made using supported "
            "online payment methods."
        )
    },
    {
        "keywords": ["delivery", "shipping"],
        "answer": (
            "Delivery timelines depend on the customer's "
            "location and the product."
        )
    }
]


# --------------------------------------------------
# 3. WORKFLOW STATE
# --------------------------------------------------

class TicketState(TypedDict, total=False):

    # Input
    ticket: str

    # Classification
    category: str

    # Retrieved information
    order_id: str
    order_info: str
    faq_context: str

    # Draft and review
    draft: str
    review_decision: str
    review_feedback: str
    retries: int

    # Error handling
    error: str
    status: str

    # Execution history
    logs: list[str]


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def record(state, node, message, **updates):
    """Record node execution and return updated state."""

    logs = state.get("logs", []).copy()
    logs.append(f"{node}: {message}")

    return {
        **updates,
        "logs": logs
    }


def ask_llm(prompt, max_attempts=3):
    """
    Call Groq with retry and exponential backoff.
    Waits 1 second, then 2 seconds between attempts.
    """

    for attempt in range(max_attempts):

        try:

            response = llm.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0
            )

            return response.choices[0].message.content.strip()

        except Exception:

            if attempt == max_attempts - 1:
                raise

            time.sleep(2 ** attempt)


# --------------------------------------------------
# 5. NODE 1 - CLASSIFY TICKET
# --------------------------------------------------

def classify_ticket(state: TicketState):

    try:

        prompt = f"""
        Classify the customer support ticket.

        Choose exactly one category:
        order, faq, other.

        order = questions about a specific order,
        its delivery, tracking or status.

        faq = general questions about returns,
        refunds, payments, shipping or policies.

        other = anything else.

        Return only the category name.

        Ticket:
        {state["ticket"]}
        """

        result = ask_llm(prompt).lower().strip()
        category = result.split()[0].strip(".,!\"'")

        if category not in ["order", "faq", "other"]:
            raise ValueError(
                f"Invalid classification: {result}"
            )

        print(f"\n[CLASSIFY] Category: {category}")

        return record(
            state,
            "classify",
            f"Ticket classified as {category}",
            category=category,
            error=""
        )

    except Exception as exc:

        return record(
            state,
            "classify",
            f"Classification failed: {exc}",
            error=f"Classification failed: {exc}",
            category="other"
        )


# --------------------------------------------------
# 6. NODE 2A - ORDER LOOKUP
# --------------------------------------------------

def lookup_order(state: TicketState):

    order_match = re.search(
        r"ORD-\d+",
        state["ticket"],
        re.IGNORECASE
    )

    if not order_match:

        info = "No order ID was found in the ticket."

        return record(
            state,
            "lookup_order",
            info,
            order_info=info
        )

    order_id = order_match.group().upper()
    order = ORDERS.get(order_id)

    if not order:

        info = f"Order {order_id} was not found."

    else:

        info = (
            f"Order ID: {order_id}\n"
            f"Item: {order['item']}\n"
            f"Status: {order['status']}"
        )

    print(f"\n[ORDER LOOKUP] {info}")

    return record(
        state,
        "lookup_order",
        info,
        order_id=order_id,
        order_info=info
    )


# --------------------------------------------------
# 7. NODE 2B - FAQ SEARCH
# --------------------------------------------------

def search_faq(state: TicketState):

    ticket = state["ticket"].lower()

    matching_answers = []

    for faq in FAQS:

        if any(
            keyword in ticket
            for keyword in faq["keywords"]
        ):

            matching_answers.append(faq["answer"])

    if matching_answers:

        context = "\n".join(matching_answers)

    else:

        context = (
            "No matching FAQ information was found. "
            "Do not invent a company policy."
        )

    print("\n[FAQ SEARCH] Search completed.")

    return record(
        state,
        "faq_search",
        "FAQ search completed",
        faq_context=context
    )


# --------------------------------------------------
# 8. NODE 3 - DRAFT RESPONSE
# --------------------------------------------------

def draft_reply(state: TicketState):

    try:

        if state["category"] == "order":
            context = state.get(
                "order_info",
                "No order information available."
            )

        else:
            context = state.get(
                "faq_context",
                "No FAQ information available."
            )

        prompt = f"""
        You are a professional customer support agent.

        Write a helpful, polite and concise response.

        Customer ticket:
        {state["ticket"]}

        Available information:
        {context}

        Previous review feedback:
        {state.get("review_feedback", "None")}

        Rules:
        - Use only the available information.
        - Never invent order details or company policies.
        - If information is unavailable, clearly say so.
        - Be professional and empathetic.
        - Return only the customer response.
        """

        draft = ask_llm(prompt)

        print("\n[DRAFT] Response generated.")

        return record(
            state,
            "draft",
            "Response drafted",
            draft=draft,
            error=""
        )

    except Exception as exc:

        return record(
            state,
            "draft",
            f"Draft generation failed: {exc}",
            error=f"Draft generation failed: {exc}"
        )


# --------------------------------------------------
# 9. NODE 4 - REVIEW RESPONSE
# --------------------------------------------------

def review_reply(state: TicketState):

    try:

        prompt = f"""
        Review this customer support response.

        Customer ticket:
        {state["ticket"]}

        Available facts:
        {state.get("order_info", "")}
        {state.get("faq_context", "")}

        Draft response:
        {state["draft"]}

        Check:
        1. Is the response factually supported?
        2. Does it answer the customer?
        3. Is the tone polite and professional?
        4. Does it avoid invented information?

        Return exactly one word:
        PASS, REVISE, or FAIL.

        PASS = response is acceptable.
        REVISE = response can be improved.
        FAIL = response is unsafe or cannot be corrected reliably.
        """

        result = ask_llm(prompt).upper().strip()
        decision = result.split()[0].strip(".,!\"'")

        if decision not in ["PASS", "REVISE", "FAIL"]:
            raise ValueError(
                f"Invalid review decision: {result}"
            )

        retries = state.get("retries", 0)
        feedback = state.get("review_feedback", "")

        if decision == "REVISE":

            retries += 1
            feedback = (
                "The previous response needs improvement. "
                "Review the available facts and make it clearer."
            )

        print(f"\n[REVIEW] Decision: {decision}")

        return record(
            state,
            "review",
            f"Review decision: {decision}",
            review_decision=decision,
            review_feedback=feedback,
            retries=retries,
            error=""
        )

    except Exception as exc:

        return record(
            state,
            "review",
            f"Review failed: {exc}",
            error=f"Review failed: {exc}",
            review_decision="FAIL"
        )


# --------------------------------------------------
# 10. NODE 5 - PREPARE FINAL REPLY
# --------------------------------------------------

def prepare_reply(state: TicketState):

    print("\n[SEND] Reply approved.")
    print("\nFinal customer response:")
    print(state["draft"])

    return record(
        state,
        "prepare_reply",
        "Reply approved and prepared (sending simulated)",
        status="reply_prepared"
    )


# --------------------------------------------------
# 11. NODE 6 - ESCALATE TO HUMAN
# --------------------------------------------------

def escalate_to_human(state: TicketState):

    reason = (
        state.get("error")
        or state.get("review_feedback")
        or "Ticket requires human support."
    )

    print("\n[ESCALATION] Human support required.")
    print("Reason:", reason)

    return record(
        state,
        "escalate",
        reason,
        status="human_review_required"
    )


# --------------------------------------------------
# 12. CONDITIONAL ROUTING
# --------------------------------------------------

def route_after_classification(state: TicketState):

    if state.get("error"):
        return "escalate"

    category = state.get("category")

    if category == "order":
        return "lookup_order"

    if category == "faq":
        return "faq_search"

    return "escalate"


def route_after_draft(state: TicketState):

    if state.get("error"):
        return "escalate"

    return "review"


def route_after_review(state: TicketState):

    if state.get("error"):
        return "escalate"

    decision = state.get("review_decision")

    if decision == "PASS":
        return "prepare_reply"

    if decision == "REVISE":

        if state.get("retries", 0) < MAX_RETRIES:
            return "draft"

        return "escalate"

    return "escalate"


# --------------------------------------------------
# 13. BUILD WORKFLOW GRAPH
# --------------------------------------------------

def build_workflow():

    graph = StateGraph(TicketState)

    # Register nodes
    graph.add_node("classify", classify_ticket)
    graph.add_node("lookup_order", lookup_order)
    graph.add_node("faq_search", search_faq)
    graph.add_node("draft", draft_reply)
    graph.add_node("review", review_reply)
    graph.add_node("prepare_reply", prepare_reply)
    graph.add_node("escalate", escalate_to_human)

    # Starting node
    graph.add_edge(START, "classify")

    # Classification routing
    graph.add_conditional_edges(
        "classify",
        route_after_classification,
        {
            "lookup_order": "lookup_order",
            "faq_search": "faq_search",
            "escalate": "escalate"
        }
    )

    # Retrieval nodes lead to drafting
    graph.add_edge("lookup_order", "draft")
    graph.add_edge("faq_search", "draft")

    # Drafting can continue to review or escalate
    graph.add_conditional_edges(
        "draft",
        route_after_draft,
        {
            "review": "review",
            "escalate": "escalate"
        }
    )

    # Review decision and retry loop
    graph.add_conditional_edges(
        "review",
        route_after_review,
        {
            "prepare_reply": "prepare_reply",
            "draft": "draft",
            "escalate": "escalate"
        }
    )

    # Terminal nodes
    graph.add_edge("prepare_reply", END)
    graph.add_edge("escalate", END)

    return graph.compile()


# --------------------------------------------------
# 14. RUN WORKFLOW
# --------------------------------------------------

app = build_workflow()


def run_workflow(ticket: str):

    initial_state: TicketState = {
        "ticket": ticket,
        "retries": 0,
        "logs": [],
        "status": "processing"
    }

    result = app.invoke(initial_state)

    print("\n========== WORKFLOW SUMMARY ==========")

    for log in result.get("logs", []):
        print("-", log)

    print("\nFinal status:", result.get("status"))

    if result.get("error"):
        print("Error:", result["error"])

    return result


if __name__ == "__main__":

    print("CUSTOMER SUPPORT WORKFLOW")
    print("Type 'exit' to stop.")

    while True:

        ticket = input("\nCustomer: ").strip()

        if ticket.lower() in ["exit", "quit"]:
            print("Workflow stopped.")
            break

        if not ticket:
            continue

        run_workflow(ticket)
