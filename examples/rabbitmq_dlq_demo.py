
import sys
import json
from pathlib import Path

import pika

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from rabbitmq_connection import get_rabbitmq_connection


MAIN_QUEUE = "order_events_test"
DLX_NAME = "order_events_dlx"
DLQ_NAME = "order_events_dlq"


connection = get_rabbitmq_connection()

try:
    channel = connection.channel()

    # Create Dead Letter Exchange
    channel.exchange_declare(
        exchange=DLX_NAME,
        exchange_type="direct",
        durable=True
    )

    # Create Dead Letter Queue
    channel.queue_declare(
        queue=DLQ_NAME,
        durable=True
    )

    # Bind DLQ to DLX
    channel.queue_bind(
        exchange=DLX_NAME,
        queue=DLQ_NAME,
        routing_key="failed"
    )

    # Create main test queue
    channel.queue_declare(
        queue=MAIN_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_NAME,
            "x-dead-letter-routing-key": "failed"
        }
    )

    print("[SUCCESS] DLX and DLQ created.")

    # Publish a simulated invalid event
    event = {
        "event_type": "INVALID_EVENT",
        "order_id": 2001,
        "quantity": -5
    }

    channel.confirm_delivery()

    channel.basic_publish(
        exchange="",
        routing_key=MAIN_QUEUE,
        body=json.dumps(event),
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json"
        ),
        mandatory=True
    )

    print("[PRODUCER] Invalid test message published.")

    # Receive the message
    method, properties, body = channel.basic_get(
        queue=MAIN_QUEUE,
        auto_ack=False
    )

    if method:
        print("[CONSUMER] Message received.")
        print(body.decode("utf-8"))

        # Simulate validation failure
        print("[ERROR] Invalid message detected.")

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False
        )

        print("[NACK] Message rejected.")
        print("[INFO] Check the Dead Letter Queue.")

finally:
    if connection.is_open:
        connection.close()
