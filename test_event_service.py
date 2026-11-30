
from decimal import Decimal

from event_service import log_event, get_order_events


if __name__ == "__main__":

    event_id = log_event(
        event_type="TEST_EVENT",
        order_id=999,
        details={
            "product_name": "Test Product",
            "quantity": 2,
            "price": Decimal("1250.50")
        }
    )

    print("Event created successfully!")
    print("Event ID:", event_id)

    print("\nOrder events:")

    events = get_order_events(999)

    for event in events:
        print(event)
