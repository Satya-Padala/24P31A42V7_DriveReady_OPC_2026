import uuid

from langgraph.types import Command

from graph import graph


def main():
    print("=== Santhi's Pickles - Customer Support ===")
    print("Menu: Chicken Rs 1000/kg | Prawn Rs 900/kg | Mango Rs 800/kg")
    print("Preparation: 5-6 days | Closed on Sundays")
    print("Enter an order with customer name, pickle, quantity, delivery date,")
    print("phone number and delivery address. Type 'quit' to exit.")

    while True:
        message = input("\nCustomer: ").strip()
        if message.lower() == "quit":
            print("Thank you!")
            break
        if not message:
            continue

        config = {"configurable": {"thread_id": str(uuid.uuid4())}}

        try:
            result = graph.invoke({"message": message}, config)

            if result.get("__interrupt__"):
                interrupt_data = result["__interrupt__"][0].value
                order = interrupt_data["order"]
                print("\nOWNER APPROVAL REQUIRED")
                print(f"Customer: {order['customer_name']}")
                print(f"Item: {order['item']}")
                print(f"Quantity: {order['quantity_kg']} kg")
                print(f"Delivery date: {order['delivery_date']}")
                print(f"Phone: {order['phone_number']}")
                print(f"Address: {order['delivery_address']}")
                print(f"Total: Rs {order['total_amount']}")

                answer = input("Owner approval (yes/no): ").strip()
                result = graph.invoke(Command(resume=answer), config)

            print("\nBot:", result.get("reply", "The workflow finished."))
        except Exception as error:
            print("\nBot: I couldn't process that order.")
            print("Please check that all required order details are included.")
            print("Technical detail:", error)


if __name__ == "__main__":
    main()
