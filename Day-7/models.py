from typing import Literal
from pydantic import BaseModel, Field


class PickleOrder(BaseModel):
    """Structured order passed from Customer Support to Order Manager."""

    customer_name: str = Field(description="Customer's full name")
    item: Literal["chicken pickle", "prawn pickle", "mango pickle"] = Field(
        description="One pickle product from Santhi's Pickles menu"
    )
    quantity_kg: float = Field(gt=0, description="Quantity in kilograms")
    delivery_date: str = Field(description="Requested delivery date")
    phone_number: str = Field(description="Customer contact phone number")
    delivery_address: str = Field(description="Full delivery address")
