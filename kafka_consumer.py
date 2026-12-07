
import os
import json

from confluent_kafka import Consumer

from kafka_connection import get_kafka_config, KAFKA_TOPIC


GROUP_ID = os.getenv(
    "KAFKA_GROUP_ID",
    "order-analytics-group"
)


def start_consumer():

    config = get_kafka_config()

    config.update({
        "group.id": GROUP_ID,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False
    })

    consumer = Consumer(config)

    consumer.subscribe([KAFKA_TOPIC])

    print("[CONSUMER] Kafka consumer started.")
    print(f"Topic: {KAFKA_TOPIC}")
    print(f"Consumer Group: {GROUP_ID}")

    try:

        while True:

            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                print(f"[ERROR] {message.error()}")
                continue

            event = json.loads(
                message.value().decode("utf-8")
            )

            print("\n[CONSUMER] Event received.")
            print(f"Partition: {message.partition()}")
            print(f"Offset: {message.offset()}")

            print(json.dumps(event, indent=4))

            consumer.commit(
                message=message,
                asynchronous=False
            )

            print("[COMMIT] Offset saved.")

    except KeyboardInterrupt:

        print("\n[INFO] Kafka consumer stopped.")

    finally:

        consumer.close()


if __name__ == "__main__":

    start_consumer()
