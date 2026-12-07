
from datetime import datetime, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128
from pymongo.errors import DuplicateKeyError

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


# RabbitMQ event deserialization
def deserialize_event_data(value):

    if isinstance(value, dict):

        result = {}

        for key, item in value.items():

            if key in ("price", "total_price") and isinstance(item, str):
                result[key] = Decimal128(Decimal(item))

            elif key == "created_at" and isinstance(item, str):
                result[key] = datetime.fromisoformat(item)

            else:
                result[key] = deserialize_event_data(item)

        return result

    if isinstance(value, list):
        return [
            deserialize_event_data(item)
            for item in value
        ]

    return value


# Unique index for idempotency
def ensure_event_indexes():

    collection = get_events_collection()

    collection.create_index(
        "event_id",
        unique=True,
        sparse=True,
        name="unique_event_id"
    )


# Store RabbitMQ event
def save_rabbitmq_event(event):

    collection = get_events_collection()

    document = {
        "event_id": event["event_id"],
        "event_type": event["event_type"],
        "order_id": event["order_id"],
        "source": event["source"],
        "details": deserialize_event_data(
            event["details"]
        ),
        "created_at": datetime.fromisoformat(
            event["created_at"]
        )
    }

    try:

        collection.insert_one(document)

        return True

    except DuplicateKeyError:

        if collection.find_one(
            {"event_id": event["event_id"]},
            {"_id": 1}
        ):
            return False

        raise
