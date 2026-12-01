from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from models import PickleOrder
from tools import MENU, create_llm, save_order


class PickleState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str
    orders_file: str


def customer_support(state: PickleState) -> dict:
    """
    Role 1: talks to the customer and converts the message into a
    validated PickleOrder. A supplied order is used by the path tests.
    """
    if state.get("order"):
        order = PickleOrder.model_validate(state["order"])
    else:
        prompt = f"""
You are the Customer Support Agent for Santhi's Pickles.
Extract the customer's order from the message and return the required
structured fields.

Menu and prices per kg:
- chicken pickle: Rs 1000
- prawn pickle: Rs 900
- mango pickle: Rs 800

Orders take 5-6 days to prepare. The shop is closed on Sundays.
Use only the exact menu item names above. Do not invent missing customer
details; if a required field is missing, explain that the customer must
provide it before an order can be prepared.

Customer message: {state['message']}
"""
        llm = create_llm()
        extractor = llm.with_structured_output(PickleOrder)
        order = extractor.invoke(prompt)

    order_data = order.model_dump()
    order_data["price_per_kg"] = MENU[order.item]
    order_data["total_amount"] = round(MENU[order.item] * order.quantity_kg, 2)
    return {"order": order_data}


def owner_approval(state: PickleState) -> dict:
    """Pause here and wait for the owner; do not perform side effects here."""
    decision = interrupt({
        "question": "Santhi's Pickles: approve this order?",
        "order": state["order"],
    })
    approved = str(decision).strip().lower() in {"yes", "y"}
    return {"approved": approved}


def operations(state: PickleState) -> dict:
    """Role 2: records the order only after the owner approves it."""
    order = state["order"]
    save_order(order, state.get("orders_file", "data/orders.csv"))
    return {
        "reply": (
            f"Order confirmed for {order['customer_name']}: "
            f"{order['quantity_kg']} kg {order['item']}. "
            f"Total: Rs {order['total_amount']}. "
            "Preparation takes 5-6 days."
        )
    }


def decline(state: PickleState) -> dict:
    """Do not save an order that the owner rejects."""
    return {
        "reply": (
            "The order was not approved, so it has not been saved. "
            "Please contact Santhi's Pickles if you need any changes."
        )
    }


def route_after_approval(state: PickleState) -> str:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(PickleState)
builder.add_node("customer_support", customer_support)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "customer_support")
builder.add_edge("customer_support", "owner_approval")
builder.add_conditional_edges(
    "owner_approval",
    route_after_approval,
    {"operations": "operations", "decline": "decline"},
)
builder.add_edge("operations", END)
builder.add_edge("decline", END)

# The checkpointer is required for interrupt/resume.
graph = builder.compile(checkpointer=InMemorySaver())
