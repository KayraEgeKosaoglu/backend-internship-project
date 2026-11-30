
from datetime import datetime, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128

from mongo_database import get_events_collection


def serialize_data(value):

    if isinstance(value, Decimal):
        return Decimal128(value)

    if isinstance(value, dict):
        return {
            key: serialize_data(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            serialize_data(item)
            for item in value
        ]

    return value


def log_event(event_type, order_id, details):

    collection = get_events_collection()

    event = {
        "event_type": event_type,
        "order_id": order_id,
        "source": "order-api",
        "details": serialize_data(details),
        "created_at": datetime.now(timezone.utc)
    }

    result = collection.insert_one(event)

    return str(result.inserted_id)


def get_order_events(order_id):

    collection = get_events_collection()

    events = collection.find({
        "order_id": order_id
    }).sort([
        ("created_at", 1),
        ("_id", 1)
    ])

    return list(events)
