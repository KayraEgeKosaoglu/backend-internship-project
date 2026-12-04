
import os
import json
from datetime import datetime, timezone

import pika

from rabbitmq_connection import get_rabbitmq_connection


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
                content_type="application/json"
            ),
            mandatory=True
        )

        print("[PRODUCER] Message published successfully.")
        print(json.dumps(event, indent=4))

    finally:
        connection.close()


if __name__ == "__main__":

    event = {
        "event_type": "ORDER_CREATED",
        "order_id": 1002,
        "product_name": "Gaming Mouse",
        "quantity": 3,
        "price": 850,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    publish_event(event)
