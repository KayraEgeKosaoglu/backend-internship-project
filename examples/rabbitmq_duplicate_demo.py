
import sys

from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from event_serializer import build_order_event
from rabbitmq_producer import publish_event


test_order = {
    "id": 1005,
    "product_name": "Duplicate Test Laptop",
    "quantity": 1,
    "price": Decimal("35000.00"),
    "total_price": Decimal("35000.00"),
    "status": "created",
    "created_at": datetime.now(timezone.utc)
}


event = build_order_event(
    "ORDER_CREATED",
    test_order["id"],
    test_order
)


print("[TEST] Publishing first message.")

publish_event(event)


print("[TEST] Publishing duplicate message.")

publish_event(event)


print("\n[SUCCESS] Both messages published.")
print(f"Shared Event ID: {event['event_id']}")
