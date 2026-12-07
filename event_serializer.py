
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4


def serialize_event_data(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, datetime):

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: serialize_event_data(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            serialize_event_data(item)
            for item in value
        ]

    return value


def build_order_event(event_type, order_id, details):

    return {
        "event_id": str(uuid4()),
        "event_type": event_type,
        "order_id": order_id,
        "source": "order-api",
        "details": serialize_event_data(details),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
