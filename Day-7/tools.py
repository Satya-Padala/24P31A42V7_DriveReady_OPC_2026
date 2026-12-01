import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MENU = {
    "chicken pickle": 1000,
    "prawn pickle": 900,
    "mango pickle": 800,
}

def create_llm():
    """Create the Groq chat model only when a live customer order is parsed."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise RuntimeError(
            "GROQ_API_KEY is missing. Add your real Groq API key to the .env file."
        )
    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0.2,
        max_retries=3,
    )


def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved pickle order to a CSV file."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "customer_name",
        "item",
        "quantity_kg",
        "delivery_date",
        "phone_number",
        "delivery_address",
        "price_per_kg",
        "total_amount",
    ]

    file_exists = file_path.exists() and file_path.stat().st_size > 0
    with file_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields)
        if not file_exists:
            writer.writeheader()
        writer.writerow({field: order.get(field, "") for field in fields})
