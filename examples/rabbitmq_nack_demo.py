
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rabbitmq_connection import get_rabbitmq_connection

QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "order_events")


def process_message(channel, method, properties, body):

    print(f"\nMessage: {body.decode('utf-8')}")
    print(f"Redelivered: {method.redelivered}")

    if not method.redelivered:

        print("[ERROR] Simulated processing failure.")

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )

        print("[NACK] Message returned to queue.")

    else:

        print("[SUCCESS] Message processed.")

        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )

        print("[ACK] Message acknowledged.")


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

    print("[INFO] NACK test consumer started.")

    channel.start_consuming()

except KeyboardInterrupt:
    print("\n[INFO] Consumer stopped.")

finally:
    if connection.is_open:
        connection.close()
