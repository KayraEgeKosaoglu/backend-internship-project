
import os

import pika
from dotenv import load_dotenv

load_dotenv()


def get_rabbitmq_connection():

    credentials = pika.PlainCredentials(
        username=os.environ["RABBITMQ_DEFAULT_USER"],
        password=os.environ["RABBITMQ_DEFAULT_PASS"]
    )

    parameters = pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "127.0.0.1"),
        port=int(os.getenv("RABBITMQ_PORT", "5672")),
        virtual_host="/",
        credentials=credentials,
        heartbeat=60,
        connection_attempts=3,
        retry_delay=2,
        blocked_connection_timeout=30
    )

    return pika.BlockingConnection(parameters)


if __name__ == "__main__":

    connection = get_rabbitmq_connection()

    try:
        channel = connection.channel()

        print("[SUCCESS] RabbitMQ connection established.")
        print("[SUCCESS] RabbitMQ channel opened.")
        print(f"Connection open: {connection.is_open}")
        print(f"Channel open: {channel.is_open}")

        channel.close()

    finally:
        connection.close()

    print("[INFO] RabbitMQ connection closed.")
