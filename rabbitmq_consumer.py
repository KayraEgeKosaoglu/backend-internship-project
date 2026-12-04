
import os
import json
import time

from rabbitmq_connection import get_rabbitmq_connection


QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "order_events")


def process_message(channel, method, properties, body):

    try:
        event = json.loads(body.decode("utf-8"))

        print("\n[CONSUMER] Message received:")
        print(json.dumps(event, indent=4))

        print("[CONSUMER] Processing message...")

        time.sleep(2)

        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )

        print("[CONSUMER] Message processed successfully.")
        print("[CONSUMER] ACK sent.")

    except Exception as error:

        print(f"[ERROR] {error}")

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False
        )


def start_consumer():

    connection = get_rabbitmq_connection()

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True
        )

        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=process_message,
            auto_ack=False
        )

        print(f"[CONSUMER] Listening to: {QUEUE_NAME}")
        print("[INFO] Press CTRL+C to exit.")

        channel.start_consuming()

    except KeyboardInterrupt:
        print("\n[INFO] Consumer stopped.")

    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    start_consumer()
