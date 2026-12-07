
import json

from decimal import Decimal
from confluent_kafka import Producer

from kafka_connection import get_kafka_config, KAFKA_TOPIC
from event_serializer import build_order_event


def publish_kafka_event(event):

    config = get_kafka_config()

    config.update({
        "acks": "all",
        "enable.idempotence": True,
        "delivery.timeout.ms": 10000
    })

    producer = Producer(config)

    delivery_errors = []

    def delivery_report(error, message):

        if error is not None:

            delivery_errors.append(error)
            print(f"[ERROR] {error}")

        else:

            print("[SUCCESS] Kafka event published.")
            print(f"Topic: {message.topic()}")
            print(f"Partition: {message.partition()}")
            print(f"Offset: {message.offset()}")

    producer.produce(
        topic=KAFKA_TOPIC,
        key=str(event["order_id"]),
        value=json.dumps(event).encode("utf-8"),
        callback=delivery_report
    )

    remaining = producer.flush(15)

    if remaining > 0 or delivery_errors:
        raise RuntimeError("Kafka delivery failed.")

    return event["event_id"]


if __name__ == "__main__":

    order = {
        "id": 4001,
        "product_name": "Kafka Test Laptop",
        "quantity": 2,
        "price": Decimal("25000.00")
    }

    event = build_order_event(
        "ORDER_CREATED",
        order["id"],
        order
    )

    event_id = publish_kafka_event(event)

    print(f"Event ID: {event_id}")
