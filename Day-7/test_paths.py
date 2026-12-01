"""Test both approval paths without needing a Groq API key."""

import csv
import tempfile
import uuid
from pathlib import Path

from langgraph.types import Command

from graph import graph
from models import PickleOrder


SAMPLE_ORDER = PickleOrder(
    customer_name="Rahul",
    item="mango pickle",
    quantity_kg=2,
    delivery_date="10 December 2026",
    phone_number="9876543210",
    delivery_address="Kakinada, Andhra Pradesh",
).model_dump()


def run_path(approval: str, csv_path: str):
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    # Passing an order directly bypasses LLM extraction for this test.
    paused = graph.invoke(
        {"order": SAMPLE_ORDER, "orders_file": csv_path},
        config,
    )
    assert paused.get("__interrupt__"), "Graph did not pause for owner approval."

    completed = graph.invoke(Command(resume=approval), config)
    return completed


def count_data_rows(csv_path: str) -> int:
    path = Path(csv_path)
    if not path.exists():
        return 0
    with path.open("r", newline="", encoding="utf-8") as file:
        return sum(1 for _ in csv.DictReader(file))


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        yes_file = str(Path(temp_dir) / "approved_orders.csv")
        yes_result = run_path("yes", yes_file)
        yes_rows = count_data_rows(yes_file)

        print("YES path:", yes_result["reply"])
        print("Rows saved after YES:", yes_rows)
        assert yes_rows == 1, f"Expected 1 saved row, got {yes_rows}"

        no_file = str(Path(temp_dir) / "rejected_orders.csv")
        no_result = run_path("no", no_file)
        no_rows = count_data_rows(no_file)

        print("\nNO path:", no_result["reply"])
        print("Rows saved after NO:", no_rows)
        assert no_rows == 0, f"Expected 0 saved rows, got {no_rows}"

    print("\nPASS: both approval paths behave correctly.")


if __name__ == "__main__":
    main()
