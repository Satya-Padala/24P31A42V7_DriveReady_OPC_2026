"""
Day 8 intentional bug demonstration.

The incorrect node saves the order BEFORE interrupt().
When the owner resumes the graph, LangGraph restarts this node from its
beginning, so save_order runs a second time. The CSV receives two rows.
Run this file to reproduce the issue safely in a separate CSV file.
"""

import csv
import tempfile
import uuid
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from tools import save_order


SAMPLE_ORDER = {
    "customer_name": "Rahul",
    "item": "mango pickle",
    "quantity_kg": 2,
    "delivery_date": "10 December 2026",
    "phone_number": "9876543210",
    "delivery_address": "Kakinada, Andhra Pradesh",
    "price_per_kg": 800,
    "total_amount": 1600,
}


def broken_owner_approval(state):
    # INTENTIONALLY WRONG: side effect happens before interrupt().
    save_order(state["order"], state["orders_file"])
    decision = interrupt({"question": "Approve this order?"})
    return {"approved": str(decision).strip().lower() in {"yes", "y"}}


builder = StateGraph(dict)
builder.add_node("broken_approval", broken_owner_approval)
builder.add_edge(START, "broken_approval")
builder.add_edge("broken_approval", END)
broken_graph = builder.compile(checkpointer=InMemorySaver())


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        csv_path = str(Path(temp_dir) / "broken_orders.csv")
        config = {"configurable": {"thread_id": str(uuid.uuid4())}}

        paused = broken_graph.invoke(
            {"order": SAMPLE_ORDER, "orders_file": csv_path},
            config,
        )
        print("Paused for approval:", bool(paused.get("__interrupt__")))

        completed = broken_graph.invoke(Command(resume="yes"), config)
        print("Resumed and completed:", bool(completed))

        with open(csv_path, "r", newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))

        print("CSV data rows after one approval:", len(rows))
        print("Expected for this intentionally broken version: 2 rows")
        assert len(rows) == 2, "The demonstration did not reproduce the expected duplicate."
        print("BUG REPRODUCED: the order was saved twice.")


if __name__ == "__main__":
    main()
