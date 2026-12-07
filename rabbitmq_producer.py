
import os
import json
import logging

from decimal import Decimal
from datetime import datetime, timezone

import pika

from rabbitmq_connection import get_rabbitmq_connection
from event_serializer import build_order_event


logger = logging.getLogger(__name__)

QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "order_events")


def publish_event(event):

    connection = get_rabbitmq_connection()

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True
        )

        channel.confirm_delivery()

        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(event).encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=event["event_id"],
                type=event["event_type"]
            ),
            mandatory=True
        )

        logger.info(
            "Event published: %s",
            event["event_id"]
        )

        return event["event_id"]

    finally:
        if connection.is_open:
            connection.close()


def publish_order_event(event_type, order_id, details):

    event = build_order_event(
        event_type,
        order_id,
        details
    )

    return publish_event(event)


if __name__ == "__main__":

    test_order = {
        "id": 1004,
        "product_name": "Integration Test Monitor",
        "quantity": 2,
        "price": Decimal("4500.50"),
        "total_price": Decimal("9001.00"),
        "status": "created",
        "created_at": datetime.now(timezone.utc)
    }

    event_id = publish_order_event(
        "ORDER_CREATED",
        test_order["id"],
        test_order
    )

    print("[SUCCESS] Order event published.")
    print(f"Event ID: {event_id}")
