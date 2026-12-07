
import sys
import json

from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from event_serializer import build_order_event


order = {
    "id": 1003,
    "product_name": "Test Monitor",
    "quantity": 2,
    "price": Decimal("7500.50"),
    "total_price": Decimal("15001.00"),
    "status": "created",
    "created_at": datetime.now(timezone.utc)
}


event = build_order_event(
    "ORDER_CREATED",
    order["id"],
    order
)

print(json.dumps(event, indent=4))

print("\n[SUCCESS] Event serialization completed.")
