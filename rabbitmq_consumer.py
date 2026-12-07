
import os
import json
from kafka_producer import publish_kafka_event
import pika

from pymongo.errors import PyMongoError

from rabbitmq_connection import get_rabbitmq_connection

from event_service import (
    save_rabbitmq_event,
    ensure_event_indexes
)


QUEUE_NAME = os.getenv(
    "RABBITMQ_QUEUE",
    "order_events"
)

RETRY_QUEUE = f"{QUEUE_NAME}_retry"
DLQ_NAME = f"{QUEUE_NAME}_dead"

MAX_RETRIES = 3
RETRY_DELAY_MS = 5000


VALID_EVENTS = {
    "ORDER_CREATED",
    "ORDER_UPDATED",
    "ORDER_STATUS_CHANGED",
    "ORDER_DELETED"
}


def declare_queues(channel):

    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True
    )

    channel.queue_declare(
        queue=RETRY_QUEUE,
        durable=True,
        arguments={
            "x-message-ttl": RETRY_DELAY_MS,
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": QUEUE_NAME
        }
    )

    channel.queue_declare(
        queue=DLQ_NAME,
        durable=True
    )


def validate_event(event):

    required_fields = {
        "event_id",
        "event_type",
        "order_id",
        "source",
        "details",
        "created_at"
    }

    if not isinstance(event, dict):
        raise ValueError("Invalid JSON object.")

    if not required_fields.issubset(event):
        raise ValueError("Missing event fields.")

    if event["event_type"] not in VALID_EVENTS:
        raise ValueError("Invalid event type.")

    if not isinstance(event["event_id"], str) or not event["event_id"]:
        raise ValueError("Invalid event ID.")

    if type(event["order_id"]) is not int or event["order_id"] <= 0:
        raise ValueError("Invalid order ID.")

    if not isinstance(event["details"], dict):
        raise ValueError("Invalid details.")

    if not isinstance(event["source"], str):
        raise ValueError("Invalid source.")

    if not isinstance(event["created_at"], str):
        raise ValueError("Invalid creation date.")


def forward_message(
    channel,
    properties,
    body,
    destination,
    retry_count,
    error
):

    channel.basic_publish(
        exchange="",
        routing_key=destination,
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json",
            message_id=properties.message_id,
            type=properties.type,
            headers={
                "retry_count": retry_count,
                "last_error": str(error)[:500]
            }
        ),
        mandatory=True
    )


def process_message(channel, method, properties, body):

    retry_count = 0

    try:

        headers = properties.headers or {}

        retry_count = headers.get("retry_count", 0)

        if type(retry_count) is not int or retry_count < 0:
            retry_count = 0
            raise ValueError("Invalid retry counter.")

        event = json.loads(body.decode("utf-8"))

        validate_event(event)

        print("\n[CONSUMER] Event received.")
        print(f"Event ID: {event['event_id']}")
        print(f"Event Type: {event['event_type']}")
        print(f"Order ID: {event['order_id']}")
        print(f"Retry Count: {retry_count}")

              inserted = save_rabbitmq_event(event)

        if inserted:
            print("[MONGODB] Event saved successfully.")
        else:
            print("[DUPLICATE] Event already exists.")

        try:
            publish_kafka_event(event)

            print("[KAFKA] Event forwarded successfully.")

        except Exception as error:

            print(f"[KAFKA ERROR] {error}")

            if retry_count < MAX_RETRIES:

                forward_message(
                    channel,
                    properties,
                    body,
                    RETRY_QUEUE,
                    retry_count + 1,
                    error
                )

                print("[RETRY] Kafka delivery will be retried.")

            else:

                forward_message(
                    channel,
                    properties,
                    body,
                    DLQ_NAME,
                    retry_count,
                    error
                )

                print("[DLQ] Kafka delivery failed.")

    except (ValueError, KeyError, TypeError, ArithmeticError) as error:

        forward_message(
            channel,
            properties,
            body,
            DLQ_NAME,
            retry_count,
            error
        )

        print(f"[INVALID EVENT] {error}")
        print("[DLQ] Invalid message stored.")

    channel.basic_ack(
        delivery_tag=method.delivery_tag
    )

    print("[ACK] Message acknowledged.")


def start_consumer():

    ensure_event_indexes()

    print("[MONGODB] Event indexes ready.")

    connection = get_rabbitmq_connection()

    try:

        channel = connection.channel()

        declare_queues(channel)

        channel.confirm_delivery()

        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=process_message,
            auto_ack=False
        )

        print(f"[CONSUMER] Listening to: {QUEUE_NAME}")
        print(f"[RETRY QUEUE] {RETRY_QUEUE}")
        print(f"[DEAD LETTER QUEUE] {DLQ_NAME}")
        print("[INFO] Press CTRL+C to exit.")

        channel.start_consuming()

    except KeyboardInterrupt:

        print("\n[INFO] Consumer stopped.")

    finally:

        if connection.is_open:
            connection.close()


if __name__ == "__main__":

    start_consumer()
